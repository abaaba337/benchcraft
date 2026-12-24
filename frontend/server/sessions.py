"""Terminal sessions: a command on a pseudo-terminal, which any number of pages can watch."""
import fcntl
import os
import pty
import queue
import secrets
import select
import signal
import struct
import subprocess
import sys
import termios
import threading
import time
from pathlib import Path

from .errors import Refused
from .process import child_env

HISTORY_BYTES = 1_000_000
QUEUE_CHUNKS = 2_000
CHILD = str(Path(__file__).with_name("pty_child.py"))


class Session:
    def __init__(self, argv, cwd, task, kind, label, env=None):
        self.id = secrets.token_hex(8)
        self.argv, self.task, self.kind, self.label = argv, task, kind, label
        self.exit_code = None
        self.started = time.time()
        self.ended = None
        self._history = bytearray()
        self._watchers = set()
        self._lock = threading.Lock()
        self._size = (24, 80)
        self._master, slave = pty.openpty()
        self._closed = False
        try:
            self._set_size(24, 80)
            self._process = subprocess.Popen(
                [sys.executable, "-I", CHILD, *argv], cwd=cwd, stdin=slave, stdout=slave, stderr=slave,
                start_new_session=True,
                env=child_env(TERM="xterm-256color", COLORTERM="truecolor", **(env or {})))
        except OSError:
            os.close(self._master)
            raise
        finally:
            os.close(slave)
        threading.Thread(target=self._read, daemon=True).start()

    @property
    def running(self):
        return self.exit_code is None

    def summary(self):
        return {"id": self.id, "task": self.task, "kind": self.kind, "label": self.label,
                "running": self.running, "exitCode": self.exit_code, "started": self.started,
                "ended": self.ended}

    def _read(self):
        while True:
            # Checked before select, so that output written just before the exit is still read
            finished = self._process.poll() is not None
            ready, _, _ = select.select([self._master], [], [], 0.1 if finished else 0.5)
            if ready:
                try:
                    data = os.read(self._master, 65536)
                except OSError:  # Linux reports the closed terminal as an error
                    data = b""
                if data:
                    self._publish(data)
                    continue
                self._process.wait()
                break
            if finished:
                break
        with self._lock:
            self._closed = True
            os.close(self._master)
            self.exit_code = self._process.returncode
            self.ended = time.time()
            watchers = list(self._watchers)
        for watcher in watchers:
            self._offer(watcher, None)

    def _publish(self, data):
        with self._lock:
            self._history += data
            if len(self._history) > HISTORY_BYTES:
                cut = self._history.find(b"\n", len(self._history) - HISTORY_BYTES)
                del self._history[:cut + 1 if cut >= 0 else -HISTORY_BYTES]
            for watcher in self._watchers:
                self._offer(watcher, data)

    @staticmethod
    def _offer(watcher, data):
        try:
            watcher.put_nowait(data)
        except queue.Full:
            # A page that stopped reading is cut off; it reconnects and gets the history
            with watcher.mutex:
                watcher.queue.clear()
                watcher.queue.append(None)
                watcher.not_empty.notify()

    def watch(self):
        """Return (output so far, queue of new output). None in the queue means the end."""
        watcher = queue.Queue(QUEUE_CHUNKS)
        with self._lock:
            history = bytes(self._history)
            if self._closed:
                watcher.put(None)
            else:
                self._watchers.add(watcher)
        return history, watcher

    def unwatch(self, watcher):
        """Stop watching, and wake up whoever waits on the queue."""
        with self._lock:
            self._watchers.discard(watcher)
        self._offer(watcher, None)

    def write(self, data):
        view = memoryview(data)
        while view:
            with self._lock:
                if self._closed:
                    return
                # Never block while holding the lock: the reader needs it to drain the output
                _, ready, _ = select.select([], [self._master], [], 0)
                if ready:
                    view = view[os.write(self._master, view[:512]):]
                    continue
            time.sleep(0.01)

    def _set_size(self, rows, cols):
        fcntl.ioctl(self._master, termios.TIOCSWINSZ, struct.pack("HHHH", rows, cols, 0, 0))

    def resize(self, rows, cols, redraw=False):
        rows, cols = max(2, min(rows, 500)), max(10, min(cols, 1000))
        with self._lock:
            if self._closed:
                return
            if redraw and (rows, cols) == self._size:
                # A page that reconnects at the same size still needs full-screen programs to redraw
                self._set_size(rows - 1, cols)
            self._set_size(rows, cols)
            self._size = (rows, cols)

    def _signal(self, number):
        try:
            os.killpg(self._process.pid, number)
        except (ProcessLookupError, PermissionError):
            pass

    def stop(self, wait=None):
        """End the command. Test runs get time to remove their containers after an interrupt."""
        gentle = self.kind != "agent"
        steps = [(signal.SIGINT, wait or 20)] if gentle else []
        steps += [(signal.SIGHUP, wait or 3), (signal.SIGTERM, wait or 3), (signal.SIGKILL, 3)]
        for number, seconds in steps:
            self._signal(number)
            end = time.time() + seconds
            while time.time() < end:
                if not self.running:
                    return
                time.sleep(0.05)


class Sessions:
    """All sessions of this server. They live until the server stops."""

    def __init__(self):
        self._all = {}
        self._lock = threading.Lock()

    def list(self):
        return [s.summary() for s in self._all.values()]

    def get(self, session_id):
        session = self._all.get(session_id)
        if not session:
            raise Refused("session_missing", status=404)
        return session

    def running(self, kind, task=None, label=None):
        return next((s for s in list(self._all.values()) if s.running and s.kind == kind
                     and (task is None or s.task == task) and (label is None or s.label == label)), None)

    def start(self, argv, cwd, task, kind, label, env=None, alone=None):
        """Start a command. `alone` names an error to raise if one of the same kind is running."""
        with self._lock:
            if alone:
                other = self.running(kind)
                if other:
                    raise Refused(alone, status=409, task=other.task)
            # Keep one finished session for each purpose
            for old in [s for s in self._all.values()
                        if not s.running and (s.task, s.kind, s.label) == (task, kind, label)]:
                del self._all[old.id]
            try:
                session = Session(argv, cwd, task, kind, label, env)
            except OSError as error:
                raise Refused("start_failed", detail=str(error)) from error
            self._all[session.id] = session
            return session

    def stop_all(self):
        threads = [threading.Thread(target=s.stop, args=(5,)) for s in self._all.values() if s.running]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
