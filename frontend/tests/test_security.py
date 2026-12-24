"""Token, Host and Origin checks, and paths that try to leave the workspace."""
import os
from urllib.parse import urlencode

from .helpers import FAKE_CLI, ServerCase, Socket, program


class Requests(ServerCase):
    def status(self, method="GET", path="/api/state", body=None, **headers):
        return self.request(method, path, body, **headers)[0].status

    def test_listens_on_loopback_only(self):
        self.assertEqual(self.server.server_address[0], "127.0.0.1")

    def test_token(self):
        self.assertEqual(self.status(), 200)
        for wrong in (None, "Bearer ", "Bearer wrong", self.app.token, f"Basic {self.app.token}", "Bearer \xe9"):
            self.assertEqual(self.status(Authorization=wrong), 401, wrong)
        self.assertEqual(self.status(path=f"/api/state?token={self.app.token}", Authorization=None), 401)

    def test_host(self):
        self.assertEqual(self.status(Host=f"localhost:{self.port}"), 200)
        for host in ("evil.example", f"evil.example:{self.port}", "127.0.0.1", f"127.0.0.1.evil:{self.port}"):
            self.assertEqual(self.status(Host=host), 403, host)
            self.assertEqual(self.status(path="/", Host=host), 403, host)

    def test_origin(self):
        self.assertEqual(self.status(Origin=f"http://{self.host}"), 200)
        for origin in ("http://evil.example", "null", f"https://{self.host}", "http://127.0.0.1:1"):
            self.assertEqual(self.status(Origin=origin), 403, origin)
            self.assertEqual(self.status("POST", "/api/stop", {}, Origin=origin), 403, origin)
        self.assertEqual(self.status("POST", "/api/stop", {}, Origin=None), 403)

    def test_simple_cross_site_forms_are_refused(self):
        self.assertEqual(self.status("POST", "/api/stop", {}, Content_Type="text/plain"), 400)

    def test_page_loads_without_token_and_holds_no_secret(self):
        for path in ("/", "/app.js", "/images/favicon.svg"):
            response, data = self.request("GET", path, Authorization=None)
            self.assertEqual(response.status, 200, path)
            self.assertNotIn(self.app.token.encode(), data)
            self.assertIn("frame-ancestors 'none'", response.headers["Content-Security-Policy"])

    def test_static_paths(self):
        for path in ("/../server/app.py", "/%2e%2e/server/app.py", "//etc/passwd", "/vendor/", "/AGENTS.md"):
            self.assertEqual(self.status(path=path), 404, path)

    def test_unknown_actions(self):
        for path in ("/api/", "/api/__class__", "/api/nothing", "/api/state/x"):
            self.assertEqual(self.status(path=path), 404, path)

    def test_websocket(self):
        program(self.bin, "claude", FAKE_CLI)
        self.new_task()
        session = self.ok("agent", task="heat-flow", agent="claude", mode="start")["id"]
        for expected, options in (
                (101, {}), (401, {"token": "wrong"}), (401, {"token": ""}),
                (403, {"origin": "http://evil.example"}), (403, {"origin": ""}),
                (403, {"host": "evil.example"})):
            client = Socket(self, session, **options)
            self.assertEqual(client.status, expected, options)
            client.close()
        missing = Socket(self, "0000")
        self.assertEqual(missing.status, 404)
        missing.close()


class Files(ServerCase):
    def setUp(self):
        super().setUp()
        self.workspace = self.new_task()
        self.secret = self.root / "secret.txt"
        self.secret.write_text("secret")

    def read(self, path):
        return self.get("/api/file?" + urlencode({"task": "heat-flow", "path": path}))

    def write(self, path, text="x", version=None):
        return self.post("file", task="heat-flow", path=path, text=text, version=version)

    def test_edit(self):
        status, file = self.read("gates.md")
        self.assertEqual(status, 200)
        self.assertEqual(self.write("gates.md", file["text"] + "note\n", file["version"])[0], 200)
        self.assertTrue((self.workspace / "gates.md").read_text().endswith("note\n"))
        # The page still has the old version
        self.assertEqual(self.write("gates.md", "old", file["version"])[1]["error"], "file_changed")
        self.assertEqual(self.write("gates.md", "new", None)[1]["error"], "file_exists")
        self.assertEqual(self.write("new.txt")[0], 200)
        self.assertEqual([p.name for p in self.workspace.glob(".workbench-*")], [])

    def test_mode_is_kept(self):
        script = self.workspace / "run.sh"
        script.write_text("a")
        script.chmod(0o755)
        self.assertEqual(self.write("run.sh", "b", self.read("run.sh")[1]["version"])[0], 200)
        self.assertEqual(script.stat().st_mode & 0o777, 0o755)

    def test_paths_outside(self):
        for path in ("../../README.md", "..", "a/../../b", str(self.secret), "/etc/passwd", "a\\..\\b",
                     "gates.md\0", "./gates.md"):
            self.assertEqual(self.read(path)[0], 403, path)
            self.assertEqual(self.write(path)[0], 403, path)
        self.assertEqual(self.get("/api/files?task=heat-flow&path=..")[0], 403)

    def test_symbolic_links(self):
        os.symlink(self.secret, self.workspace / "link.txt")
        os.symlink(self.root, self.workspace / "folder")
        for path in ("link.txt", "folder/secret.txt"):
            self.assertEqual(self.read(path)[0], 403, path)
            self.assertEqual(self.write(path)[0], 403, path)
        self.assertEqual(self.write("folder/new.txt")[0], 403)
        self.assertEqual(self.get("/api/files?task=heat-flow&path=folder")[0], 403)
        self.assertEqual(self.secret.read_text(), "secret")
        kinds = {e["name"]: e["type"] for e in self.get("/api/files?task=heat-flow")[1]["entries"]}
        self.assertEqual(kinds["folder"], "link")

    def test_linked_workspace(self):
        os.symlink(self.workspace, self.repo / "benchmark/other-task")
        self.assertEqual(self.get("/api/files?task=other-task")[0], 404)
        for name in ("..", "../benchmark", "", "Heat"):
            self.assertEqual(self.get(f"/api/files?task={name}")[0], 400, name)

    def test_git_and_source_are_protected(self):
        for folder in ("repository/.git", "source"):
            (self.workspace / folder).mkdir(parents=True)
        self.assertEqual(self.write("repository/.git/config")[1]["error"], "path_git")
        self.assertEqual(self.write("source/a.py")[1]["error"], "source_read_only")
        self.assertEqual(self.write(".workbench.json")[0], 403)

    def test_binary_files(self):
        (self.workspace / "a.bin").write_bytes(b"\xff\0")
        self.assertEqual(self.read("a.bin")[1]["error"], "not_text")
        os.mkfifo(self.workspace / "pipe")
        self.assertEqual(self.read("pipe")[1]["error"], "not_text")
