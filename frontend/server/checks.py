"""Test runs and the review. Every run is planned first, so that the user sees the exact command."""
import re
import secrets
import shlex

from .errors import Refused
from .process import capture, find

# Also keeps a value from being read as an option
WORD = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:/@-]{0,99}")
MAX_RUNS = 50


def tools(paths):
    """What the test runs need, and whether it is there."""
    harbor = capture(["harbor", "--version"], timeout=20) if find("harbor") else (None, "", "")
    # Docker counts only when its engine answers
    docker = (capture(["docker", "info", "--format", "{{.ServerVersion}}"], timeout=20)
              if find("docker") else (None, "", ""))
    docker_ok = docker[0] == 0 and bool(re.match(r"\d", docker[1].strip()))
    return {
        "upstream": {"ready": paths.upstream_ready(), "found": paths.upstream_ready(), "version": ""},
        "tasks": {"ready": (paths.upstream / "tasks").is_dir(), "found": (paths.upstream / "tasks").is_dir(),
                  "version": ""},
        "harbor": {"ready": harbor[0] == 0, "found": bool(find("harbor")),
                   "version": harbor[1].strip()[:40] if harbor[0] == 0 else ""},
        "uv": {"ready": bool(find("uv")), "found": bool(find("uv")), "version": ""},
        "docker": {"ready": docker_ok, "found": bool(find("docker")),
                   "version": docker[1].strip()[:40] if docker_ok else ""},
    }


def _word(options, key):
    value = options.get(key)
    if not isinstance(value, str) or not WORD.fullmatch(value):
        raise Refused("option_" + key)
    return value


def _count(options):
    value = options.get("runs", 1)
    if type(value) is not int or not 1 <= value <= MAX_RUNS:
        raise Refused("option_runs", most=MAX_RUNS)
    return value


class Checks:
    def __init__(self, paths, tasks, review, sessions):
        self.paths, self.tasks, self.review, self.sessions = paths, tasks, review, sessions
        self._plans = {}

    def plan(self, name, check, options):
        """Return the command and whether it costs money. Nothing runs yet."""
        folder = self.tasks.folder(name)
        jobs, rubrics = str(folder / "jobs"), self.paths.upstream / "rubrics"
        costly, runs, needs = False, 1, ()
        if check == "fetch":
            argv = ["bash", str(self.paths.fetch_upstream), "--with-tasks"]
        elif check == "static":
            argv, needs = ["bash", str(self.paths.check_script), str(self.tasks.package(name))], ("upstream",)
        elif check in ("oracle", "nop"):
            runs, needs = _count(options), ("harbor", "docker")
            argv = ["harbor", "run", "-p", str(self.tasks.package(name)), "-a", check, "-k", str(runs),
                    "-n", "1", "-o", jobs]
            costly = self.tasks.package_info(name)["costly"]
        elif check == "rubric":
            argv = ["harbor", "check", "-r", str(rubrics / "task-implementation.toml"),
                    "-m", _word(options, "model"), "-o", jobs, str(self.tasks.package(name))]
            costly, needs = True, ("upstream", "harbor", "docker")
        elif check == "trial":
            runs = _count(options)
            argv = ["harbor", "run", "-p", str(self.tasks.package(name)), "-a", _word(options, "agent"),
                    "-m", _word(options, "model"), "-k", str(runs), "-n", "1", "-o", jobs]
            costly, needs = True, ("harbor", "docker")
        elif check == "analyze":
            job = options.get("job")
            if job not in self.tasks.jobs(name):
                raise Refused("option_job")
            argv = ["harbor", "analyze", "-r", str(rubrics / "trial-analysis.toml"),
                    "-m", _word(options, "model"), "-o", jobs, str(folder / "jobs" / job)]
            costly, needs = True, ("upstream", "harbor", "docker")
        elif check == "review":
            self.tasks.require_gates(name)
            argv = self.review.submit_command(name, options.get("scope"))
            costly, needs = options["scope"] == "full", ("upstream", "tasks", "harbor", "docker")
            runs = self.review.planned_runs(name) if costly else 1
        else:
            raise Refused("check_unknown")
        if needs:
            state = tools(self.paths)
            missing = [tool for tool in needs if not state[tool]["ready"]]
            if missing:
                raise Refused("tools_missing", status=409, tools=", ".join(missing))
        plan = secrets.token_hex(8)
        self._plans = {plan: (name, check, argv, costly)}  # Only the latest plan can be started
        return {"plan": plan, "command": shlex.join(argv), "costly": costly, "runs": runs}

    def run(self, plan, confirmed):
        if plan not in self._plans:
            raise Refused("plan_expired", status=409)
        name, check, argv, costly = self._plans[plan]
        if costly and confirmed is not True:
            raise Refused("not_confirmed", status=409)
        self._plans = {}
        return self.sessions.start(argv, self.tasks.folder(name), name, "check", check, alone="check_running")
