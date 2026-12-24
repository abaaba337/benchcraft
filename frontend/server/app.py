"""HTTP and WebSocket front door.

A page that can open a terminal can run anything, so every request is checked:
- the server listens on 127.0.0.1 only;
- Host must be this server's own address, which defeats DNS rebinding;
- Origin must be this server's own origin, which defeats other web pages;
- everything under /api/ needs the token made at this start. It travels in a header, not in a
  cookie, because browsers send cookies to every port of a host.
The page itself (public files of this repository) loads without the token and can do nothing alone.
"""
import hmac
import json
import re
import secrets
import socket
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from . import agents, checks, files
from .errors import Refused
from .paths import Paths
from .publish import Publish
from .review import Review
from .sessions import Sessions
from .tasks import GIT_PROTOCOLS, Tasks, first_prompt
from .websocket import Closed, WebSocket, accept_key

WEB = Path(__file__).resolve().parents[1] / "web"
TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8",
         ".css": "text/css; charset=utf-8", ".svg": "image/svg+xml"}
IMAGES = ["favicon.svg", "flow2bench-wide-light.svg", "flow2bench-wide-dark.svg"]
MAX_BODY = 5_000_000


class App:
    def __init__(self, paths=None):
        self.paths = paths or Paths()
        self.token = secrets.token_urlsafe(32)
        self.sessions = Sessions()
        self.tasks = Tasks(self.paths)
        self.review = Review(self.paths, self.tasks)
        self.checks = checks.Checks(self.paths, self.tasks, self.review, self.sessions)
        self.publish = Publish(self.paths, self.tasks, self.review, self.sessions)
        # Only these files can be served, by exact name
        self.static = {"/" + p.relative_to(WEB).as_posix(): p for p in WEB.rglob("*") if p.suffix in TYPES}
        self.static["/"] = WEB / "index.html"
        self.static.update({f"/images/{n}": self.paths.repo / "assets" / n for n in IMAGES})

    # What the page can ask for. Each method takes the request's values and returns JSON.

    def get_state(self, q):
        return {"tasks": self.tasks.names(), "sessions": self.sessions.list(),
                "skill": self.paths.gate_script.is_file()}

    def get_agents(self, q):
        return agents.detect()

    def get_tools(self, q):
        return checks.tools(self.paths)

    def get_task(self, q):
        name = q.get("task")
        return {"name": name, "workspace": f"benchmark/{name}", "gates": self.tasks.gates(name),
                "source": self.tasks.source(name), "package": self.tasks.package_info(name),
                "jobs": self.tasks.jobs(name), "sessions": self.sessions.list()}

    def get_folders(self, q):
        return files.list_choices(q.get("path"))

    def get_files(self, q):
        return files.list_folder(self.tasks.folder(q.get("task")), q.get("path") or "")

    def get_file(self, q):
        return files.read_text(self.tasks.folder(q.get("task")), q.get("path") or "")

    def get_submit(self, q):
        return {"review": self.review.state(q.get("task")), "repository": self.publish.state(q.get("task"))}

    def post_file(self, q):
        if not isinstance(q.get("text"), str) or not isinstance(q.get("path"), str):
            raise Refused("bad_request")
        return files.write_text(self.tasks.folder(q.get("task")), q["path"], q["text"], q.get("version"))

    def post_task(self, q):
        name, source = q.get("task"), q.get("source")
        if not isinstance(source, dict):
            raise Refused("bad_request")
        self.tasks.create(name, source)
        return self._clone_source(name) if source.get("kind") == "git" else {}

    def post_source(self, q):
        return self._clone_source(q.get("task"))

    def _clone_source(self, name):
        if self.sessions.running("source", name):
            raise Refused("source_running", status=409)
        return self.sessions.start(self.tasks.clone_source_command(name), self.tasks.folder(name), name,
                                   "source", "source", env=GIT_PROTOCOLS).summary()

    def post_agent(self, q):
        name, key, mode = q.get("task"), q.get("agent"), q.get("mode")
        budget = q.get("budget") or ""
        if mode not in ("start", "login") or not isinstance(budget, str) or len(budget) > 200:
            raise Refused("bad_request")
        agent = agents.get(key)
        self.tasks.folder(name)
        label = key if mode == "start" else f"{key}-login"
        running = self.sessions.running("agent", name, label)
        if running:
            return running.summary()
        argv = (agent["login"] if mode == "login"
                else agent["start"](first_prompt(self.tasks, name, " ".join(budget.split()))))
        # The repository root, where the agents find AGENTS.md and the skills
        return self.sessions.start(argv, self.paths.repo, name, "agent", label).summary()

    def post_plan(self, q):
        options = q.get("options") or {}
        if not isinstance(options, dict):
            raise Refused("bad_request")
        return self.checks.plan(q.get("task"), q.get("check"), options)

    def post_run(self, q):
        return self.checks.run(q.get("plan"), q.get("confirmed")).summary()

    def post_stop(self, q):
        session = self.sessions.get(q.get("session"))
        threading.Thread(target=session.stop, daemon=True).start()
        return {}

    def post_settings(self, q):
        return {"path": self.review.own_settings(q.get("task"))}

    def post_repository(self, q):
        return self.publish.clone(q.get("task"), q.get("url") or "").summary()

    def post_preview(self, q):
        return self.publish.preview(q.get("task"), q.get("branch"))

    def post_commit(self, q):
        return self.publish.commit(q.get("task"), q.get("branch"), q.get("message"), q.get("staged"))

    def post_pushplan(self, q):
        return self.publish.plan_push(q.get("task"))

    def post_push(self, q):
        return self.publish.push(q.get("plan")).summary()


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version, sys_version = "flow2bench", ""
    timeout = 60

    @property
    def app(self):
        return self.server.app

    def log_message(self, *args):
        pass

    def do_GET(self):
        self._answer("get")

    def do_POST(self):
        self._answer("post")

    def _hosts(self):
        port = self.server.server_address[1]
        return (f"127.0.0.1:{port}", f"localhost:{port}")

    def _check_address(self, origin_required):
        hosts, origins = self.headers.get_all("Host", []), self.headers.get_all("Origin", [])
        if len(hosts) != 1 or hosts[0].lower() not in self._hosts():
            raise Refused("wrong_host", status=403)
        if origins != [f"http://{hosts[0].lower()}"] and (origins or origin_required):
            raise Refused("wrong_origin", status=403)

    def _check_token(self, given):
        if not hmac.compare_digest(given.encode("utf-8", "replace"), self.app.token.encode()):
            raise Refused("wrong_token", status=401)

    def _answer(self, method):
        try:
            url = urlsplit(self.path)
            upgrade = "upgrade" in self.headers
            self._check_address(origin_required=method == "post" or upgrade)
            if not url.path.startswith("/api/"):
                return self._send_static(url.path if method == "get" else "")
            if upgrade:
                return self._terminal(url.path)
            scheme, _, given = self.headers.get("Authorization", "").partition(" ")
            self._check_token(given if scheme == "Bearer" else "")
            values = (self._body() if method == "post"
                      else {k: v[0] for k, v in parse_qs(url.query).items()})
            action = getattr(self.app, f"{method}_{url.path[5:]}", None) if url.path[5:].isalpha() else None
            if not action:
                raise Refused("not_found", status=404)
            self._send_json(200, action(values))
        except Refused as refused:
            self._send_json(refused.status, refused.as_json())
        except (BrokenPipeError, ConnectionResetError, TimeoutError):
            self.close_connection = True
        except Exception as error:  # A bug or a full disk: the page should say so, not hang
            self._send_json(500, {"error": "internal", "detail": f"{type(error).__name__}: {error}",
                                  "params": {}})

    def _body(self):
        try:
            length = int(self.headers.get("Content-Length", ""))
        except ValueError:
            length = -1
        if not 0 <= length <= MAX_BODY or self.headers.get_content_type() != "application/json":
            raise Refused("bad_request")
        try:
            values = json.loads(self.rfile.read(length))
        except ValueError as error:
            raise Refused("bad_request") from error
        if not isinstance(values, dict):
            raise Refused("bad_request")
        return values

    def _head(self, status, kind, length):
        if status >= 400:
            self.close_connection = True  # The body of a refused request may be unread
        sockets = " ".join(f"ws://{host}" for host in self._hosts())
        self.send_response(status)
        for name, value in {
            "Content-Type": kind, "Content-Length": str(length), "Cache-Control": "no-store",
            "X-Content-Type-Options": "nosniff", "X-Frame-Options": "DENY", "Referrer-Policy": "no-referrer",
            "Cross-Origin-Resource-Policy": "same-origin", "Cross-Origin-Opener-Policy": "same-origin",
            # xterm.js sets its colours through style elements
            "Content-Security-Policy": "default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
                                       f"img-src 'self'; connect-src 'self' {sockets}; base-uri 'none'; "
                                       "form-action 'none'; frame-ancestors 'none'",
        }.items():
            self.send_header(name, value)
        if self.close_connection:
            self.send_header("Connection", "close")
        self.end_headers()

    def _send_json(self, status, value):
        data = json.dumps(value).encode()
        try:
            self._head(status, "application/json", len(data))
            self.wfile.write(data)
        except OSError:
            self.close_connection = True

    def _send_static(self, path):
        file = self.app.static.get(path)
        if not file:
            raise Refused("not_found", status=404)
        data = file.read_bytes()
        self._head(200, TYPES[file.suffix], len(data))
        self.wfile.write(data)

    # The terminal

    def _terminal(self, path):
        # Browsers cannot set headers on a WebSocket, so the token comes as a subprotocol
        offered = [p.strip() for p in self.headers.get("Sec-WebSocket-Protocol", "").split(",")]
        self._check_token(next((p[6:] for p in offered if p.startswith("token.")), ""))
        found = re.fullmatch(r"/api/terminal/(\w+)", path)
        key = self.headers.get("Sec-WebSocket-Key")
        if (not found or not key or self.headers["Upgrade"].lower() != "websocket"
                or self.headers.get("Sec-WebSocket-Version") != "13"):
            raise Refused("bad_request")
        session = self.app.sessions.get(found[1])
        self.close_connection = True
        self.send_response(101)
        for name, value in {"Upgrade": "websocket", "Connection": "Upgrade",
                            "Sec-WebSocket-Accept": accept_key(key),
                            "Sec-WebSocket-Protocol": "flow2bench"}.items():
            self.send_header(name, value)
        self.end_headers()
        self.connection.settimeout(None)
        self.connection.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        page = WebSocket(self.rfile, self.wfile)
        history, output = session.watch()
        threading.Thread(target=self._send_output, args=(page, session, history, output), daemon=True).start()
        redraw = bool(history)
        try:
            while True:
                try:
                    message = json.loads(page.receive())
                    if message["type"] == "input":
                        session.write(str(message["data"]).encode("utf-8", "replace"))
                    elif message["type"] == "resize":
                        session.resize(int(message["rows"]), int(message["cols"]), redraw)
                        redraw = False
                except (ValueError, KeyError, TypeError):
                    continue
        except (Closed, OSError):
            pass
        finally:
            session.unwatch(output)

    @staticmethod
    def _send_output(page, session, history, output):
        try:
            if history:
                page.send_bytes(history)
            while (data := output.get()) is not None:
                page.send_bytes(data)
            if not session.running:
                page.send_text(json.dumps({"type": "exit", "code": session.exit_code}))
            page.close()
        except Closed:
            pass


class Server(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, app, port=0):
        self.app = app
        super().__init__(("127.0.0.1", port), Handler)

    @property
    def address(self):
        return f"http://127.0.0.1:{self.server_address[1]}/"

    def handle_error(self, request, client_address):
        pass  # A page that closed its connection is not worth a traceback
