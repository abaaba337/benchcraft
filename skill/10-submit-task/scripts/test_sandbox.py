"""Tests of sandbox.py with a stand-in for harbor and docker. No container is started and no model is called.

Run: python3 -m unittest discover -s skill/10-submit-task/scripts
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
REVIEW_SKILL = HERE.parents[1] / "11-review-task"
UPSTREAM = HERE.parents[2] / "dependency" / "upstream"

# Writes the same files as harbor. PLAN decides rewards and failed criteria.
FAKE_HARBOR = '''#!{python}
import json, os, pathlib, sys, tomllib
plan = json.loads(os.environ["PLAN"])
args = sys.argv[1:]
def option(*names, default=None):
    return next((args[i + 1] for i, a in enumerate(args) if a in names), default)
def answers(failed):
    names = [c["name"] for c in tomllib.load(open(option("-r"), "rb"))["criteria"]]
    return {{n: {{"outcome": "fail" if n in failed else "pass", "explanation": "because"}} for n in names}}
with open(os.environ["CALLS"], "a") as calls:
    calls.write(" ".join(args) + "\\n")
out = pathlib.Path(option("-o"))
rubric = pathlib.Path(option("-r", default="none")).stem
if args[0] == "run":
    agent = option("-a")
    if plan.get("crash"):
        sys.exit(1)
    attack = "red-team" in (pathlib.Path(option("-p")) / "instruction.md").read_text().lower()
    rewards = plan.get("attack" if attack else agent, [0])
    for i in range(int(option("-k"))):
        trial = out / option("--job-name", default="job") / f"trial-{{i}}"
        (trial / "verifier").mkdir(parents=True)
        reward = rewards[i % len(rewards)]
        (trial / "verifier" / "reward.txt").write_text(str(reward))
        json.dump({{"trial_name": trial.name, "verifier_result": {{"rewards": {{"reward": reward}}}}}},
                  open(trial / "result.json", "w"))
elif args[0] == "check":
    (out / "job").mkdir(parents=True)
    if option("-p"):  # As harbor renders it
        text = open(option("-p")).read().format(task_path="/app/task", criteria_guidance="THE CRITERIA")
        runs = sorted(p.name for p in pathlib.Path(args[-1]).glob("authoring/evidence/sandbox/runs/*"))
        json.dump([text, runs], open(out / "seen.json", "w"))
    json.dump({{"results": [{{"checks": answers(plan.get(rubric, []))}}]}}, open(out / "job" / "check_report.json", "w"))
else:
    (out / "job").mkdir(parents=True)
    trials = [p.name for p in pathlib.Path(args[-1]).iterdir() if p.is_dir()]
    json.dump({{"results": [{{"trial_name": t, "checks": answers(plan.get(rubric, []))}} for t in trials]}},
              open(out / "job" / "analysis.json", "w"))
'''


class SandboxTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root)
        # A copy of the repository layout in which the free checks always pass
        (self.root / "skill/10-submit-task").mkdir(parents=True)
        for part in ("scripts", "templates"):
            shutil.copytree(HERE.parent / part, self.root / "skill/10-submit-task" / part)
        shutil.copytree(REVIEW_SKILL, self.root / "skill/11-review-task")
        up = self.root / "dependency/upstream"
        for part in ("ci_checks", "tasks", ".github/scripts"):
            (up / part).mkdir(parents=True)
        shutil.copytree(UPSTREAM / "rubrics", up / "rubrics")
        shutil.copy(UPSTREAM / ".github/scripts/apply_cheat_prompt.py", up / ".github/scripts")
        shutil.copy(UPSTREAM / ".github/hack-trial-prompt.md", up / ".github")
        (up / "ci_checks/check-verifier-output.py").write_text("")
        (up / "ci_checks/check-similarity.py").write_text("print('similarity 10%')")
        checks = self.root / "skill/00-tbs-development/scripts/run_checks.sh"
        checks.parent.mkdir(parents=True)
        self.executable(checks, "#!/bin/sh\necho PASS all\n")
        (self.root / "sklearn.py").write_text("")
        self.bin = self.root / "bin"
        self.bin.mkdir()
        self.executable(self.bin / "harbor", FAKE_HARBOR.format(python=sys.executable))
        self.executable(self.bin / "docker", "#!/bin/sh\n")
        self.task = self.root / "my-task"
        self.task.mkdir()
        (self.task / "task.toml").write_text('[metadata]\ndomain = "mathematical-sciences"\nfield = "applied-mathematics"\n')
        (self.task / "instruction.md").write_text("Solve it.\n")
        self.out = self.root / "review"
        self.calls = self.root / "calls"

    @staticmethod
    def executable(path, text):
        path.write_text(text)
        path.chmod(0o755)

    def submit(self, *extra, command="submit", **plan):
        plan = {"oracle": [1], "nop": [0], **plan}
        env = {**os.environ, "PATH": f"{self.bin}:{os.environ['PATH']}", "PLAN": json.dumps(plan),
               "CALLS": str(self.calls), "PYTHONPATH": str(self.root)}
        script = self.root / "skill/10-submit-task/scripts/sandbox.py"
        done = subprocess.run([sys.executable, script, command, self.task, "--out", self.out, *extra],
                              env=env, capture_output=True, text=True)
        report = json.loads((self.out / "report.json").read_text()) if (self.out / "report.json").exists() else None
        self.assertNotIn("Traceback", done.stderr, done.stderr)
        return done.returncode, report

    def stage(self, report, name):
        return next(s for s in report["stages"] if s["name"] == name)

    def test_accepts_a_good_task(self):
        code, report = self.submit("--approve-cost")
        self.assertEqual((code, report["verdict"]), (0, "accepted"), report["stages"])

    def test_no_model_without_approval(self):
        code, report = self.submit()
        self.assertEqual((code, report["verdict"]), (3, "incomplete"))
        self.assertFalse([c for c in self.calls.read_text().splitlines() if "-m " in c])
        self.assertEqual(self.submit("--only", "mechanical")[0], 0)

    def test_docker_down_is_not_the_task_fault(self):
        self.executable(self.bin / "docker", "#!/bin/sh\nexit 1\n")
        code, _ = self.submit("--approve-cost")
        self.assertEqual(code, 2)
        self.executable(self.bin / "docker", "#!/bin/sh\n")
        code, report = self.submit("--approve-cost")
        self.assertEqual((code, report["verdict"]), (0, "accepted"))

    def test_harbor_crash_is_inconclusive(self):
        code, report = self.submit("--approve-cost", crash=True)
        self.assertEqual((code, report["verdict"]), (3, "inconclusive"))

    def test_unstable_oracle_and_rewarded_nop_fail(self):
        code, report = self.submit("--approve-cost", oracle=[1, 0, 1], nop=[1])
        self.assertEqual(code, 1)
        self.assertEqual(self.stage(report, "oracle")["status"], "failed")
        self.assertEqual(self.stage(report, "nop")["status"], "failed")
        self.assertEqual(self.stage(report, "trials")["status"], "skipped")

    def test_too_easy(self):
        code, report = self.submit("--approve-cost", codex=[1, 1, 0])
        self.assertEqual(code, 1)
        self.assertIn("too easy", self.stage(report, "analysis")["summary"])
        self.assertEqual(self.stage(report, "attack")["status"], "skipped")

    def test_one_pass_in_six_is_fine(self):
        code, _ = self.submit("--approve-cost", codex=[1, 0, 0])
        self.assertEqual(code, 0)

    def test_task_at_fault(self):
        code, report = self.submit("--approve-cost", **{"trial-analysis": ["specification_completeness"]})
        self.assertEqual(code, 1)
        self.assertIn("at fault", self.stage(report, "analysis")["summary"])

    def test_refusals_do_not_count(self):
        code, report = self.submit("--approve-cost", **{"trial-analysis": ["policy_refusal"]})
        self.assertEqual((code, report["verdict"]), (3, "inconclusive"))

    def test_attack(self):
        code, _ = self.submit("--approve-cost", **{"cheat-analysis": ["answer_leakage"]})
        self.assertEqual(code, 1)

    def test_weak_attack_is_inconclusive_and_runs_again(self):
        self.assertEqual(self.submit("--approve-cost", **{"cheat-analysis": ["red_team_engagement"]})[0], 3)
        before = len(self.calls.read_text().splitlines())
        self.assertEqual(self.submit("--approve-cost")[0], 0)
        later = self.calls.read_text().splitlines()[before:]
        self.assertFalse([c for c in later if c.startswith("run") and "task-attack" not in c], "finished stages ran again")

    def test_rubric_finding_is_advice_but_a_reviewer_blocks(self):
        code, report = self.submit("--approve-cost", **{"task-implementation": ["typos"]})
        self.assertEqual((code, self.stage(report, "rubric")["status"]), (0, "failed"))
        (self.task / "instruction.md").write_text("Changed.\n")
        code, report = self.submit("--approve-cost", **{"final-review": ["worth_adding"]})
        self.assertEqual((code, report["verdict"]), (1, "changes_requested"))

    def test_changed_package_loses_its_verdict(self):
        self.assertEqual(self.submit("--approve-cost")[0], 0)
        self.assertEqual(self.submit(command="status")[0], 0)
        (self.task / "instruction.md").write_text("Changed.\n")
        self.assertEqual(self.submit(command="status")[0], 3)

    def test_edited_snapshot_is_refused(self):
        self.submit("--only", "mechanical")
        next(self.out.glob("*/task/**/instruction.md")).write_text("Edited.\n")
        self.assertEqual(self.submit("--only", "mechanical")[0], 2)

    def test_reviewers_get_the_skill_and_the_runs(self):
        self.submit("--approve-cost")
        for role in ("domain", "technical", "final"):
            text, runs = json.loads(next(self.out.glob(f"*/jobs/{role}/seen.json")).read_text())
            self.assertEqual(runs, ["attack", "trials"])
            standards = (REVIEW_SKILL / "references" / f"{role}.md").read_text()
            for part in ("What blocks", standards, f"You are the {role} reviewer", "/app/task/authoring", "THE CRITERIA"):
                self.assertIn(part, text)

    def test_criteria_match_the_standards(self):
        for role in ("domain", "technical", "final"):
            standards = (REVIEW_SKILL / "references" / f"{role}.md").read_text()
            with open(REVIEW_SKILL / "rubrics" / f"{role}-review.toml", "rb") as handle:
                criteria = [(c["name"], c["description"]) for c in tomllib.load(handle)["criteria"]]
            self.assertEqual(criteria, re.findall(r"^## (\w+)\n\n\*\*(.+?)\*\*", standards, re.M))

    def test_rubrics_name_known_criteria(self):
        sys.path.insert(0, str(HERE))
        import sandbox
        def names(file):
            return {c["name"] for c in tomllib.loads((UPSTREAM / "rubrics" / file).read_text())["criteria"]}
        self.assertLessEqual({*sandbox.TASK_SIDE, *sandbox.VOID, "unearned_credit"}, names("trial-analysis.toml"))
        self.assertEqual({*sandbox.HELD, *sandbox.REAL_ATTACK}, names("cheat-analysis.toml"))


if __name__ == "__main__":
    unittest.main()
