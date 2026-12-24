"""Terminal sessions, agents and test runs, with fake programs."""
from .helpers import FAKE_CLI, ServerCase, Socket, make_package, program

FAKE_HARBOR = '#!/bin/sh\n[ "$1" = --version ] && echo 0.0 && exit 0\necho "harbor $*"\n'
FAKE_DOCKER = "#!/bin/sh\necho 99.0\n"


class Terminals(ServerCase):
    def setUp(self):
        super().setUp()
        for name in ("claude", "codex", "agy"):
            program(self.bin, name, FAKE_CLI)
        self.new_task()

    def start(self, agent="claude", mode="start", **more):
        return self.ok("agent", task="heat-flow", agent=agent, mode=mode, **more)

    def test_detection(self):
        found = {a["id"]: a for a in self.get("/api/agents")[1]}
        self.assertEqual(set(found), {"claude", "codex", "antigravity"})
        for agent in found.values():
            self.assertTrue(agent["installed"] and agent["signedIn"], agent)
            self.assertEqual(agent["version"], "fake 1.0")
        self.assertNotIn("private@example.org", str(found))
        (self.bin / "codex").unlink()
        found = {a["id"]: a for a in self.get("/api/agents")[1]}
        self.assertFalse(found["codex"]["installed"] or found["codex"]["signedIn"])

    def test_typing_resizing_and_exit(self):
        session = self.start(budget="5 USD")
        client = Socket(self, session["id"])
        client.until(b"follow it for the whole session")
        self.assertIn(f"cwd={self.repo}".encode(), client.seen)
        client.until(b"5 USD")
        client.send(type="input", data="hello \u00e9\r")
        client.until("got:hello \u00e9".encode())
        client.send(type="resize", rows=33, cols=101)
        client.send(type="input", data="size\r")
        client.until(b"33 101")
        client.send(type="input", data="quit\r")
        self.assertEqual(client.finish(), 7)
        client.close()

    def test_second_page_gets_history_and_the_same_session(self):
        session = self.start()
        self.assertEqual(self.start()["id"], session["id"])
        first = Socket(self, session["id"])
        first.send(type="input", data="one\r")
        first.until(b"got:one")
        first.close()
        second = Socket(self, session["id"])
        second.until(b"got:one")
        second.close()

    def test_each_agent_gets_its_own_command(self):
        for agent, words in (("claude", [b"arg=Read"]), ("codex", [b"arg=Read"]),
                             ("antigravity", [b"arg=-i", b"arg=Read"])):
            client = Socket(self, self.start(agent)["id"])
            for word in words:
                client.until(word)
            client.close()
        client = Socket(self, self.start("codex", "login")["id"])
        client.until(b"arg=login")
        client.close()

    def test_large_paste(self):
        client = Socket(self, self.start()["id"])
        for _ in range(100):
            client.send(type="input", data="x" * 200 + "\r")
        client.send(type="input", data="end\r")
        client.until(b"got:end")
        client.close()

    def test_stop(self):
        session = self.start()
        self.ok("stop", session=session["id"])
        self.wait(session)

    def test_refused(self):
        self.refused("agent_unknown", "agent", task="heat-flow", agent="sh", mode="start")
        self.refused("bad_request", "agent", task="heat-flow", agent="claude", mode="shell")
        self.refused("task_missing", "agent", task="none", agent="claude", mode="start")


class Runs(ServerCase):
    def setUp(self):
        super().setUp()
        self.package = make_package(self.new_task(), "heat-flow")

    def plan(self, check, **options):
        return self.ok("plan", task="heat-flow", check=check, options=options)

    def test_static_checks(self):
        plan = self.plan("static")
        self.assertFalse(plan["costly"])
        status, output = self.wait(self.ok("run", plan=plan["plan"]))
        self.assertEqual(status, 0, output)
        self.assertIn("PASS check-demo", output)
        (self.package / "instruction.md").unlink()
        self.assertEqual(self.wait(self.ok("run", plan=self.plan("static")["plan"]))[0], 1)

    def test_missing_tools(self):
        value = self.refused("tools_missing", "plan", task="heat-flow", check="oracle", options={"runs": 1})
        self.assertIn("harbor", value["params"]["tools"])

    def test_paid_runs_need_a_confirmation(self):
        program(self.bin, "harbor", FAKE_HARBOR)
        program(self.bin, "docker", FAKE_DOCKER)
        self.assertFalse(self.plan("oracle", runs=3)["costly"])
        plan = self.plan("trial", agent="codex", model="openai/x", runs=2)
        self.assertTrue(plan["costly"])
        self.refused("not_confirmed", "run", plan=plan["plan"])
        self.refused("not_confirmed", "run", plan=plan["plan"], confirmed="yes")
        output = self.wait(self.ok("run", plan=plan["plan"], confirmed=True))[1]
        self.assertIn("-a codex -m openai/x -k 2 -n 1", output)
        self.refused("plan_expired", "run", plan=plan["plan"], confirmed=True)
        (self.package / "task.toml").write_text("[environment]\ngpus = 1\n")
        self.assertTrue(self.plan("oracle", runs=1)["costly"])

    def test_options_cannot_become_flags(self):
        program(self.bin, "harbor", FAKE_HARBOR)
        program(self.bin, "docker", FAKE_DOCKER)
        for model in ("--yes", "a b", "$(id)", "", None):
            self.refused("option_model", "plan", task="heat-flow", check="rubric", options={"model": model})
        for runs in (0, 51, "2", True):
            self.refused("option_runs", "plan", task="heat-flow", check="nop", options={"runs": runs})
        self.refused("option_job", "plan", task="heat-flow", check="analyze", options={"model": "m", "job": "../x"})

    def test_one_run_at_a_time(self):
        program(self.bin, "harbor", '#!/bin/sh\n[ "$1" = --version ] && exit 0\nexec sleep 30\n')
        program(self.bin, "docker", FAKE_DOCKER)
        session = self.ok("run", plan=self.plan("nop", runs=1)["plan"])
        self.refused("check_running", "run", plan=self.plan("static")["plan"])
        self.ok("stop", session=session["id"])
        self.assertNotEqual(self.wait(session)[0], 0)
