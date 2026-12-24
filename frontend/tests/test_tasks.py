"""Workspaces, the gate record and the first prompt."""
from server.errors import Refused
from server.paths import SKILL
from server.tasks import check_git_url, first_prompt

from .helpers import ServerCase, git, make_remote, make_package, set_gates


class Workspaces(ServerCase):
    def test_import_folder(self):
        workspace = self.new_task()
        self.assertIn("# Gate record: heat-flow", (workspace / "gates.md").read_text())
        task = self.get("/api/task?task=heat-flow")[1]
        self.assertEqual(task["source"]["path"], str(self.root / "project"))
        self.assertTrue(task["source"]["ready"])
        self.assertEqual(self.get("/api/state")[1]["tasks"], ["heat-flow"])
        self.assertEqual(git("status", "--porcelain", "benchmark", cwd=self.repo), "")
        self.assertEqual([p.name for p in (self.root / "project").iterdir()], ["paper.txt"])

    def test_import_git(self):
        url = make_remote(self.root)
        session = self.ok("task", task="heat-flow", source={"kind": "git", "url": url})
        status, output = self.wait(session)
        self.assertEqual(status, 0, output)
        self.assertTrue((self.repo / "benchmark/heat-flow/source/notes.txt").is_file())
        self.refused("source_cloned", "source", task="heat-flow")

    def test_refused_imports(self):
        self.new_task()
        good = {"kind": "folder", "path": str(self.root)}
        self.refused("task_exists", "task", task="heat-flow", source=good)
        for name in ("Heat", "a-b-c-d", "../x", "a b", "-a", "", None, 3):
            self.refused("task_name", "task", task=name, source=good)
        self.refused("source_missing", "task", task="other", source={"kind": "folder", "path": "/missing"})
        self.refused("source_missing", "task", task="other", source={"kind": "folder", "path": ""})
        self.refused("source_is_workspace", "task", task="other",
                     source={"kind": "folder", "path": str(self.repo / "benchmark/heat-flow")})
        self.assertFalse((self.repo / "benchmark/other").exists())

    def test_workspace_must_be_ignored(self):
        (self.repo / ".gitignore").write_text("")
        self.refused("not_ignored", "task", task="other", source={"kind": "folder", "path": str(self.root)})
        self.assertFalse((self.repo / "benchmark/other").exists())

    def test_git_addresses(self):
        for url in ("https://github.com/a/b.git", "git@github.com:a/b.git", "ssh://git@github.com/a/b", "file:///a"):
            self.assertEqual(check_git_url(url), url)
        for url in ("", "--upload-pack=x", "ext::sh -c x", "http://a/b", "/a/b", "https://a/b c",
                    "https://user:pass@github.com/a/b", "https://token@github.com/a/b"):
            with self.assertRaises(Refused, msg=url):
                check_git_url(url)

    def test_folder_picker_lists_names_only(self):
        status, found = self.get(f"/api/folders?path={self.root}")
        self.assertEqual(status, 200)
        self.assertEqual(found["folders"], ["bin", "repo"])
        self.assertEqual(self.get("/api/folders?path=/missing")[0], 400)


class Gates(ServerCase):
    def setUp(self):
        super().setUp()
        self.workspace = self.new_task()
        self.record = self.workspace / "gates.md"

    def gates(self):
        return self.get("/api/task?task=heat-flow")[1]["gates"]

    def test_progress(self):
        gates = self.gates()
        self.assertEqual((gates["open"], gates["consistent"], gates["maySubmit"]), (1, True, False))
        self.assertEqual([r["number"] for r in gates["rows"]], list(range(1, 11)))
        for passed, open_gate, may in ((3, 4, False), (8, 9, False), (9, 10, True), (10, None, True)):
            set_gates(self.record, passed)
            gates = self.gates()
            self.assertEqual((gates["open"], gates["maySubmit"]), (open_gate, may))
        self.assertEqual(gates["rows"][0]["closedBy"], "T")

    def test_every_gate_has_a_skill(self):
        for row in self.gates()["rows"]:
            self.assertEqual(row["skill"], f"skill/{row['name']}/SKILL.md")

    def test_inconsistent_records(self):
        set_gates(self.record, 9)
        good = self.record.read_text()
        for bad in (good.replace("2026-01-02", "", 1), good.replace(" passed ", " n/a ", 1),
                    good.replace("| 3 |", "| x |"), "", good.replace(" passed ", " open ", 1)):
            self.record.write_text(bad)
            gates = self.gates()
            self.assertFalse(gates["maySubmit"])
            self.assertFalse(gates["consistent"])
            self.assertTrue(gates["problems"])

    def test_first_prompt(self):
        set_gates(self.record, 1)
        name = self.gates()["rows"][1]["name"]
        prompt = first_prompt(self.app.tasks, "heat-flow", "20 USD")
        for part in (f"{SKILL}/SKILL.md", f"gate 2 ({name})", f"skill/{name}/SKILL.md",
                     str(self.root / "project"), "20 USD", "Do not push"):
            self.assertIn(part, prompt)
        self.assertIn("not set a budget", first_prompt(self.app.tasks, "heat-flow"))

    def test_a_gate_name_cannot_point_elsewhere(self):
        self.record.write_text(self.record.read_text().replace("| 1 | ", "| 1 | ../"))
        self.assertIsNone(self.gates()["rows"][0]["skill"])

    def test_package(self):
        self.assertIsNone(self.get("/api/task?task=heat-flow")[1]["package"])
        make_package(self.workspace, "heat-flow")
        self.assertEqual(self.get("/api/task?task=heat-flow")[1]["package"], {"path": "heat-flow", "costly": False})
