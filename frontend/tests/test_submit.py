"""The review sandbox, then commit and push to a bare repository on this disk. No network is used."""
from server.publish import github_name

from .helpers import ServerCase, git, make_package, make_remote, program, set_gates


class Submitting(ServerCase):
    empty = False

    def setUp(self):
        super().setUp()
        program(self.bin, "harbor", "#!/bin/sh\necho 0.0\n")
        program(self.bin, "docker", "#!/bin/sh\necho 99.0\n")
        self.workspace = self.new_task()
        self.record = self.workspace / "gates.md"
        self.package = make_package(self.workspace, "heat-flow")
        set_gates(self.record, 9)
        self.url = make_remote(self.root, self.empty)
        self.bare = self.root / "remote.git"
        self.clone = self.workspace / "repository"
        status, output = self.wait(self.ok("repository", task="heat-flow", url=self.url))
        self.assertEqual(status, 0, output)
        git("config", "user.name", "T", cwd=self.clone)
        git("config", "user.email", "t@example.org", cwd=self.clone)

    def review(self, scope="full"):
        plan = self.ok("plan", task="heat-flow", check="review", options={"scope": scope})
        self.assertEqual(plan["costly"], scope == "full")
        return self.wait(self.ok("run", plan=plan["plan"], confirmed=plan["costly"]))[0]

    def state(self):
        return self.get("/api/submit?task=heat-flow")[1]

    def preview(self, branch="main"):
        return self.ok("preview", task="heat-flow", branch=branch)

    def commit(self, staged, message="Add heat-flow", branch="main"):
        return self.post("commit", task="heat-flow", branch=branch, message=message, staged=staged)

    def push(self):
        return self.wait(self.ok("push", plan=self.ok("pushplan", task="heat-flow")["plan"]))

    def remote_files(self, branch="main"):
        return git("ls-tree", "-r", "--name-only", branch, cwd=self.bare).split()


class Reviewing(Submitting):
    def test_verdicts(self):
        self.assertIsNone(self.state()["review"]["verdict"])
        self.assertEqual(self.review("mechanical"), 0)
        review = self.state()["review"]
        self.assertEqual((review["verdict"], review["accepted"], review["current"]), ("incomplete", False, True))
        self.assertEqual(self.review(), 0)
        review = self.state()["review"]
        self.assertEqual((review["verdict"], review["accepted"]), ("accepted", True))
        self.assertEqual([s["name"] for s in review["stages"]], ["static", "trials"])
        # Any change to the package makes the verdict outdated
        (self.package / "bad").write_text("")
        review = self.state()["review"]
        self.assertEqual((review["accepted"], review["current"]), (False, False))
        self.assertEqual(self.review(), 1)
        self.assertEqual(self.state()["review"]["stages"][0]["findings"], ["f"])

    def test_full_review_needs_consent_and_gates(self):
        plan = self.ok("plan", task="heat-flow", check="review", options={"scope": "full"})
        self.assertIn("--approve-cost", plan["command"])
        self.assertGreater(plan["runs"], 1)
        self.refused("not_confirmed", "run", plan=plan["plan"])
        plan = self.ok("plan", task="heat-flow", check="review", options={"scope": "mechanical"})
        self.assertNotIn("--approve-cost", plan["command"])
        self.refused("bad_request", "plan", task="heat-flow", check="review", options={"scope": "all"})
        set_gates(self.record, 8)
        self.refused("gates_open", "plan", task="heat-flow", check="review", options={"scope": "mechanical"})

    def test_own_settings(self):
        self.assertEqual(self.ok("settings", task="heat-flow")["path"], "review.toml")
        own = self.workspace / "review.toml"
        self.assertIn("[trials]", own.read_text())
        own.write_text('[trials]\nsamples = 2\nagents = [{}]\n[attack]\nsamples = 1\nagents = []\n')
        self.ok("settings", task="heat-flow")
        plan = self.ok("plan", task="heat-flow", check="review", options={"scope": "full"})
        self.assertEqual(plan["runs"], 2)
        self.assertIn("--config", plan["command"])
        own.write_text("[trials]\n")
        self.refused("review_settings", "plan", task="heat-flow", check="review", options={"scope": "full"})


class Publishing(Submitting):
    def setUp(self):
        super().setUp()
        self.assertEqual(self.review(), 0)

    def test_whole_way(self):
        before = git("status", "--porcelain", cwd=self.repo)
        seen = self.preview()
        self.assertEqual(seen["folder"], "heat-flow")
        self.assertIn("+Compute the answer.", seen["diff"])
        self.assertEqual(self.commit(seen["staged"])[0], 200)
        plan = self.ok("pushplan", task="heat-flow")
        self.assertEqual((plan["target"], plan["branch"]), (self.url, "main"))
        self.assertEqual((len(plan["commits"]), plan["files"], plan["outside"]), (1, 3, []))
        self.assertNotIn("heat-flow/instruction.md", "" if self.empty else self.remote_files())
        status, output = self.wait(self.ok("push", plan=plan["plan"]))
        self.assertEqual(status, 0, output)
        self.assertIn("heat-flow/instruction.md", self.remote_files())
        self.assertFalse([f for f in self.remote_files() if "gates.md" in f or "review" in f])
        state = self.state()["repository"]
        self.assertTrue(state["pushed"])
        self.assertEqual(state["commits"], [])
        self.assertIsNone(state["page"])  # Not a GitHub address
        # This repository saw nothing of it
        self.assertEqual(git("status", "--porcelain", cwd=self.repo), before)
        self.assertEqual(git("branch", "--list", cwd=self.repo), "")

        # A second round adds a commit; deleted files disappear
        (self.package / "solution/solve.sh").unlink()
        self.review()
        self.assertEqual(self.commit(self.preview()["staged"], "Drop it")[0], 200)
        self.assertEqual(self.push()[0], 0)
        self.assertNotIn("heat-flow/solution/solve.sh", self.remote_files())

    def test_another_branch(self):
        self.assertEqual(self.commit(self.preview("draft")["staged"], branch="draft")[0], 200)
        self.assertEqual(self.push()[0], 0)
        self.assertIn("heat-flow/task.toml", self.remote_files("draft"))

    def test_open_gates_and_missing_acceptance_block_commit_and_push(self):
        staged = self.preview()["staged"]
        before = git("rev-list", "--all", "--count", cwd=self.clone)
        for passed in (0, 5, 8):
            set_gates(self.record, passed)
            status, value = self.commit(staged)
            self.assertEqual((status, value["error"]), (409, "gates_open"))
            self.refused("gates_open", "pushplan", task="heat-flow")
        set_gates(self.record, 9)
        self.record.write_text(self.record.read_text().replace("2026-01-02", "soon", 1))
        self.assertEqual(self.commit(staged)[1]["error"], "gates_open")
        set_gates(self.record, 9)
        (self.package / "extra").write_text("")
        self.assertEqual(self.commit(self.preview()["staged"])[1]["error"], "not_accepted")
        self.assertEqual(git("rev-list", "--all", "--count", cwd=self.clone), before)
        # Reopening a gate or changing the package after the push was shown also blocks it
        (self.package / "extra").unlink()
        self.assertEqual(self.commit(self.preview()["staged"])[0], 200)
        plan = self.ok("pushplan", task="heat-flow")["plan"]
        set_gates(self.record, 4)
        self.refused("gates_open", "push", plan=plan)
        set_gates(self.record, 9)
        plan = self.ok("pushplan", task="heat-flow")["plan"]
        (self.package / "extra").write_text("")
        self.refused("not_accepted", "push", plan=plan)

    def test_only_the_change_that_was_shown_is_committed(self):
        staged = self.preview()["staged"]
        (self.package / "instruction.md").write_text("Something else.\n")
        self.review()
        self.assertEqual(self.commit(staged)[1]["error"], "package_changed")
        (self.clone / "other.txt").write_text("x")
        git("add", "other.txt", cwd=self.clone)
        self.assertEqual(self.commit(self.preview()["staged"])[0], 200)
        self.assertNotIn("other.txt", git("ls-tree", "-r", "--name-only", "HEAD", cwd=self.clone))

    def test_remote_must_be_the_one_entered(self):
        self.assertEqual(self.commit(self.preview()["staged"])[0], 200)
        plan = self.ok("pushplan", task="heat-flow")["plan"]
        git("remote", "set-url", "origin", "https://github.com/a/b", cwd=self.clone)
        self.refused("remote_changed", "push", plan=plan)
        git("remote", "set-url", "origin", self.url, cwd=self.clone)
        git("remote", "set-url", "--push", "origin", "https://github.com/a/b", cwd=self.clone)
        self.refused("remote_changed", "pushplan", task="heat-flow")

    def test_never_forced(self):
        self.assertEqual(self.commit(self.preview()["staged"])[0], 200)
        # Someone else pushed in the meantime
        seed = self.root / "seed"
        git("commit", "-q", "--allow-empty", "-m", "theirs", cwd=seed)
        git("push", "-q", str(self.bare), "main", cwd=seed)
        theirs = git("rev-parse", "main", cwd=self.bare)
        self.assertNotEqual(self.push()[0], 0)
        self.assertEqual(git("rev-parse", "main", cwd=self.bare), theirs)

    def test_refused_branches_and_messages(self):
        for branch in ("-f", "a b", "a..b", "", None):
            self.refused("branch_name", "preview", task="heat-flow", branch=branch)
        self.assertEqual(self.commit(self.preview()["staged"], " ")[1]["error"], "message_missing")


class PublishingToAnEmptyRepository(Publishing):
    """A repository that was just created has no commit and no branch."""
    empty = True


class Addresses(ServerCase):
    def test_wrong_targets(self):
        self.new_task()
        git("remote", "add", "origin", "https://github.com/me/flow2bench.git", cwd=self.repo)
        self.refused("repository_is_this", "repository", task="heat-flow", url="git@github.com:me/flow2bench.git")
        for name in ("flow2bench", "benchcraft"):
            self.refused("repository_is_this", "repository", task="heat-flow", url=f"https://github.com/abaaba337/{name}")
        self.refused("git_url_secret", "repository", task="heat-flow", url="https://token@github.com/me/x")
        self.assertEqual(github_name("https://github.com/me/tasks.git"), "me/tasks")
        self.assertIsNone(github_name("https://github.com.evil.example/a/b"))
