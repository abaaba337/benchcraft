"""A throwaway repository, a running server and a small client for the tests."""
import base64
import http.client
import json
import os
import re
import shutil
import socket
import struct
import subprocess
import tempfile
import threading
import time
import unittest
from pathlib import Path

from server.app import App, Server
from server.paths import REPO, Paths

GIT = {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull}
TOML = '[metadata]\ndomain = "mathematical-sciences"\nfield = "applied-mathematics"\n[environment]\ngpus = 0\n'

# Stands in for every agent CLI: shows its arguments and folder, then echoes what is typed
FAKE_CLI = """#!/bin/sh
case "$*" in
  --version) echo "fake 1.0"; exit 0 ;;
  "auth status"|"login status"|"login --status") echo "private@example.org"; exit 0 ;;
esac
echo "cwd=$(pwd)"
for a in "$@"; do echo "arg=$a"; done
while read -r line; do
  [ "$line" = size ] && stty size && continue
  [ "$line" = quit ] && exit 7
  echo "got:$line"
done
"""


# Follows the command line, the exit status and the report of the real sandbox.py.
# A package is accepted once it was submitted with --approve-cost and holds no file named "bad".
FAKE_SANDBOX = """
import hashlib, json, sys
from pathlib import Path
action, task, out = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[sys.argv.index("--out") + 1])
data = b"".join(p.name.encode() + p.read_bytes() for p in sorted(task.rglob("*")) if p.is_file())
digest = hashlib.sha256(data).hexdigest()
report, bad = out / "report.json", (task / "bad").exists()
if action == "submit":
    full = "--approve-cost" in sys.argv
    verdict = "changes_requested" if bad else "accepted" if full else "incomplete"
    stages = [{"name": "static", "status": "failed" if bad else "passed", "summary": "s", "findings": ["f"] * bad},
              {"name": "trials", "status": "passed" if full else "not_run", "summary": ""}]
    out.mkdir(exist_ok=True)
    report.write_text(json.dumps({"digest": digest, "verdict": verdict, "stages": stages}))
known = json.loads(report.read_text()) if report.exists() else {}
verdict = known["verdict"] if known.get("digest") == digest else "incomplete"
print(f"Verdict: {verdict} (package {digest[:12]})")
sys.exit({"accepted": 0, "changes_requested": 1}.get(verdict, 0 if "--only" in sys.argv else 3))
"""


def git(*args, cwd):
    return subprocess.run(["git", "-c", "user.name=T", "-c", "user.email=t@example.org", *args], cwd=cwd,
                          check=True, capture_output=True, text=True, env={**os.environ, **GIT}).stdout


def program(folder, name, text):
    path = Path(folder) / name
    path.write_text(text)
    path.chmod(0o755)


def set_gates(path, passed):
    """Close the first `passed` gates of a record."""
    def row(found):
        done = int(found[1]) <= passed
        return f"| {found[1]} | {found[2]} |" + (" passed | 2026-01-02 | T | log |" if done else " open | | | |")
    path.write_text(re.sub(r"^\| (\d+) \| ([^|]+) \|.*$", row, path.read_text(), flags=re.MULTILINE))


def make_repository(root):
    """A copy of the parts of this repository that the workbench uses."""
    repo = Path(root) / "repo"
    shutil.copytree(REPO / "skill", repo / "skill", ignore=shutil.ignore_patterns("*.zip", "__pycache__"))
    shutil.copytree(REPO / "assets", repo / "assets")
    (repo / "benchmark").mkdir()
    (repo / ".gitignore").write_text("benchmark/*/\n")
    next((repo / "skill").glob("*/scripts/sandbox.py")).write_text(FAKE_SANDBOX)
    for folder in ("ci_checks", "rubrics", "tasks"):
        (repo / "dependency/upstream" / folder).mkdir(parents=True)
    (repo / "dependency/upstream/ci_checks/check-demo.sh").write_text('test -f "$1/instruction.md"\n')
    git("init", "-q", "-b", "main", cwd=repo)
    return repo


def make_remote(root, empty=False):
    """A bare repository that stands in for the user's own repository on GitHub."""
    seed, bare = Path(root) / "seed", Path(root) / "remote.git"
    seed.mkdir()
    git("init", "-q", "-b", "main", cwd=seed)
    if empty:
        git("init", "-q", "--bare", "-b", "main", str(bare), cwd=root)
        return f"file://{bare}"
    (seed / "notes.txt").write_text("mine\n")
    git("add", "-A", cwd=seed)
    git("commit", "-q", "-m", "seed", cwd=seed)
    git("clone", "-q", "--bare", str(seed), str(bare), cwd=root)
    return f"file://{bare}"


def make_package(workspace, name):
    package = workspace / name
    (package / "solution").mkdir(parents=True)
    (package / "task.toml").write_text(TOML)
    (package / "instruction.md").write_text("Compute the answer.\n")
    (package / "solution/solve.sh").write_text("echo 1\n")
    return package


class Socket:
    """A WebSocket client."""

    def __init__(self, case, session, host=None, origin=None, token=None):
        self.raw = socket.create_connection(("127.0.0.1", case.port), timeout=15)
        lines = [f"GET /api/terminal/{session} HTTP/1.1", f"Host: {host or case.host}", "Upgrade: websocket",
                 "Connection: Upgrade", "Sec-WebSocket-Version: 13",
                 "Sec-WebSocket-Key: " + base64.b64encode(os.urandom(16)).decode(),
                 "Sec-WebSocket-Protocol: benchcraft, token." + (case.app.token if token is None else token)]
        if origin != "":
            lines.append(f"Origin: {origin or 'http://' + case.host}")
        self.raw.sendall(("\r\n".join(lines) + "\r\n\r\n").encode())
        self.stream = self.raw.makefile("rb")
        self.status = int(self.stream.readline().split()[1])
        while self.stream.readline() not in (b"\r\n", b""):
            pass
        self.seen, self.exit = b"", None

    def send(self, **message):
        data, mask = json.dumps(message).encode(), os.urandom(4)
        head = struct.pack("!BB", 0x81, 0x80 | len(data)) if len(data) < 126 else struct.pack(
            "!BBH", 0x81, 0x80 | 126, len(data))
        self.raw.sendall(head + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(data)))

    def _next(self):
        first, size = self.stream.read(2)
        if size == 126:
            size = struct.unpack("!H", self.stream.read(2))[0]
        elif size == 127:
            size = struct.unpack("!Q", self.stream.read(8))[0]
        data = self.stream.read(size)
        if first & 15 == 2:
            self.seen += data
        elif first & 15 == 1:
            self.exit = json.loads(data)["code"]
        return first & 15

    def until(self, text):
        while text not in self.seen:
            if self._next() == 8:
                raise AssertionError(f"{text!r} not in {self.seen!r}")

    def finish(self):
        while self._next() != 8:
            pass
        return self.exit

    def close(self):
        self.stream.close()
        self.raw.close()


class ServerCase(unittest.TestCase):
    """Each test gets its own repository, fake programs and server."""

    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="workbench-test-")).resolve()
        self.repo = make_repository(self.root)
        self.bin = self.root / "bin"
        self.bin.mkdir()
        self.saved = dict(os.environ)
        # The home folder is a fake one, so that no program of the real user is found or started
        os.environ.update(GIT, HOME=str(self.root), PATH=f"{self.bin}:/usr/bin:/bin")
        self.app = App(Paths(self.repo))
        self.server = Server(self.app)
        self.port = self.server.server_address[1]
        self.host = f"127.0.0.1:{self.port}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.app.sessions.stop_all()
        os.environ.clear()
        os.environ.update(self.saved)
        shutil.rmtree(self.root)

    def request(self, method, path, body=None, **headers):
        base = {"Host": self.host, "Authorization": f"Bearer {self.app.token}"}
        if method == "POST":
            base |= {"Origin": f"http://{self.host}", "Content-Type": "application/json"}
        base |= {k.replace("_", "-"): v for k, v in headers.items()}
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=60)
        connection.request(method, path, None if body is None else json.dumps(body),
                           {k: v for k, v in base.items() if v is not None})
        response = connection.getresponse()
        data = response.read()
        connection.close()
        return response, data

    def get(self, path):
        response, data = self.request("GET", path)
        return response.status, json.loads(data)

    def post(self, action, **body):
        response, data = self.request("POST", f"/api/{action}", body)
        return response.status, json.loads(data)

    def ok(self, action, **body):
        status, value = self.post(action, **body)
        self.assertEqual(status, 200, value)
        return value

    def refused(self, code, action, **body):
        status, value = self.post(action, **body)
        self.assertGreaterEqual(status, 400, value)
        self.assertEqual(value["error"], code, value)
        return value

    def new_task(self, name="heat-flow"):
        project = self.root / "project"
        project.mkdir(exist_ok=True)
        (project / "paper.txt").write_text("result\n")
        self.ok("task", task=name, source={"kind": "folder", "path": str(project)})
        return self.repo / "benchmark" / name

    def wait(self, session):
        """Wait for a session to end and return its exit status and output."""
        found = self.app.sessions.get(session["id"])
        end = time.time() + 60
        while found.running and time.time() < end:
            time.sleep(0.02)
        self.assertFalse(found.running, "the command did not end")
        return found.exit_code, bytes(found._history).decode()
