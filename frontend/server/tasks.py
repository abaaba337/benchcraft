"""Task workspaces: creating them, the gate record, the task package and the first prompt."""
import json
import os
import re
import shutil
import sys
import tomllib
from urllib.parse import urlsplit

from .errors import Refused
from .paths import SKILL
from .process import capture

# Upstream allows at most three words joined by hyphens
NAME = re.compile(r"[a-z0-9]+(-[a-z0-9]+){0,2}")
RECORD = ".workbench.json"
NOT_PACKAGES = {"source", "repository", "jobs", "review"}
GIT_PROTOCOLS = {"GIT_ALLOW_PROTOCOL": "https:ssh:file", "GIT_LFS_SKIP_SMUDGE": "1"}


def check_git_url(url):
    """Accept https, ssh and file addresses that carry no password."""
    if not url or url.startswith("-") or re.search(r"[\s\x00-\x1f]", url):
        raise Refused("git_url")
    if re.fullmatch(r"[\w.-]+@[\w.-]+:[^:]+", url):
        return url
    try:
        parts = urlsplit(url)
        secret = parts.password or (parts.scheme == "https" and parts.username)
    except ValueError as error:
        raise Refused("git_url") from error
    if parts.scheme not in ("https", "ssh", "file"):
        raise Refused("git_url")
    if secret:
        raise Refused("git_url_secret")
    return url


class Tasks:
    def __init__(self, paths):
        self.paths = paths
        self._gates = {}

    # Workspaces

    def folder(self, name):
        if not isinstance(name, str) or not NAME.fullmatch(name) or len(name) > 64:
            raise Refused("task_name")
        folder = self.paths.benchmark / name
        if folder.is_symlink() or not (folder / "gates.md").is_file():
            raise Refused("task_missing", status=404)
        return folder

    def names(self):
        if not self.paths.benchmark.is_dir():
            return []
        return sorted(p.name for p in self.paths.benchmark.iterdir()
                      if NAME.fullmatch(p.name) and not p.is_symlink() and (p / "gates.md").is_file())

    def create(self, name, source):
        if not isinstance(name, str) or not NAME.fullmatch(name) or len(name) > 64:
            raise Refused("task_name")
        folder = self.paths.benchmark / name
        if folder.exists() or folder.is_symlink():
            raise Refused("task_exists", status=409)
        # The workspace holds reference solutions and hidden data
        status, _, _ = capture(["git", "check-ignore", "-q", f"benchmark/{name}/gates.md"],
                               cwd=self.paths.repo)
        if status == 1:
            raise Refused("not_ignored")
        if source.get("kind") == "folder":
            path = os.path.realpath(os.path.expanduser(source.get("path") or ""))
            if not source.get("path") or not os.path.isdir(path):
                raise Refused("source_missing")
            if path == str(self.paths.repo) or path.startswith(str(self.paths.benchmark) + os.sep):
                raise Refused("source_is_workspace")
            record = {"source": {"kind": "folder", "path": path}}
        elif source.get("kind") == "git":
            record = {"source": {"kind": "git", "url": check_git_url(source.get("url") or "")}}
        else:
            raise Refused("source_missing")
        try:
            template = self.paths.gate_template.read_text(encoding="utf-8")
        except OSError as error:
            raise Refused("skill_missing") from error
        folder.mkdir(parents=True)
        self.save_record(name, record)
        (folder / "gates.md").write_text(template.replace("<task-name>", name), encoding="utf-8")
        return folder

    def record(self, name):
        try:
            return json.loads((self.folder(name) / RECORD).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}

    def save_record(self, name, record):
        path = self.paths.benchmark / name / RECORD
        temporary = path.with_name(RECORD + ".new")
        temporary.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
        temporary.replace(path)

    def source(self, name):
        source = self.record(name).get("source")
        if not source:
            return None
        path = str(self.folder(name) / "source") if source["kind"] == "git" else source["path"]
        return {**source, "path": path, "ready": os.path.isdir(path)}

    def clone_source_command(self, name):
        source = self.source(name)
        if not source or source["kind"] != "git":
            raise Refused("source_missing")
        if source["ready"]:
            raise Refused("source_cloned", status=409)
        return ["git", "clone", "--progress", "--", source["url"], source["path"]]

    # Gates

    def gates(self, name):
        """The state of the gates, as the skill's own script judges it."""
        path = self.folder(name) / "gates.md"
        info = path.stat()
        key = (info.st_mtime_ns, info.st_size, self.paths.gate_script.stat().st_mtime_ns
               if self.paths.gate_script.is_file() else 0)
        cached = self._gates.get(name)
        if cached and cached[0] == key:
            return cached[1]
        status, output, errors = capture([sys.executable, "-I", str(self.paths.gate_script), str(path)])
        found = re.search(r"^Open gate: (\d+)", output, re.MULTILINE)
        rows = []
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            cells = [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
            if len(cells) == 6 and cells[0].isdigit():
                rows.append(dict(zip(("number", "name", "status", "date", "closedBy", "evidence"),
                                     [int(cells[0]), *cells[1:]])))
                rows[-1]["skill"] = self._skill_of(cells[1])
        result = {
            "rows": rows,
            "consistent": status == 0,
            "open": int(found[1]) if found else None,
            "problems": [line[5:] for line in output.splitlines() if line.startswith("FAIL ")]
                        or ([errors.strip()] if status != 0 else []),
        }
        # The review is gate 10 itself, so it may still be open
        result["maySubmit"] = (status == 0 and result["open"] in (None, 10) and len(rows) == 10
                               and all(r["status"] == "passed" for r in rows if r["number"] < 10))
        self._gates[name] = (key, result)
        return result

    def _skill_of(self, gate):
        """Each gate is named after its skill. Returns the skill's entry file, or None."""
        path = f"skill/{gate}/SKILL.md"
        return path if re.fullmatch(r"[a-z0-9-]+", gate) and (self.paths.repo / path).is_file() else None

    def require_gates(self, name):
        gates = self.gates(name)
        if not gates["maySubmit"]:
            raise Refused("gates_open", status=409, gate=gates["open"] or "?",
                          detail="\n".join(gates["problems"]))

    # The task package

    def packages(self, name):
        """Task packages in the workspace, best guess first."""
        found = [p.parent for p in self.folder(name).glob("*/task.toml")
                 if p.parent.name not in NOT_PACKAGES and not p.parent.is_symlink()]
        return sorted(found, key=lambda p: (p.name != name, p.name))

    def package(self, name):
        packages = self.packages(name)
        if not packages:
            raise Refused("package_missing", status=409, task=name)
        return packages[0]

    def package_info(self, name):
        packages = self.packages(name)
        if not packages:
            return None
        info = {"path": packages[0].name, "costly": False}
        try:
            settings = tomllib.loads((packages[0] / "task.toml").read_text(encoding="utf-8"))
            environment = settings.get("environment", {})
            # A GPU task runs on hosted machines, which are not free
            info["costly"] = bool(environment.get("gpus") or environment.get("backend"))
        except (OSError, ValueError, AttributeError):
            pass  # The static checks report a broken task.toml
        return info

    def jobs(self, name):
        folder = self.folder(name) / "jobs"
        if not folder.is_dir():
            return []
        jobs = [p for p in folder.iterdir() if p.is_dir() and not p.is_symlink()
                and re.fullmatch(r"\w[\w.-]*", p.name)]
        return [p.name for p in sorted(jobs, key=lambda p: p.stat().st_mtime, reverse=True)[:50]]


def first_prompt(tasks, name, budget=""):
    """What the agent is told when it starts. It points at the skills and does not repeat them."""
    gates, source = tasks.gates(name), tasks.source(name)
    workspace = f"benchmark/{name}"
    lines = [
        f"Read {SKILL}/SKILL.md in this repository and follow it for the whole session.",
        f"The task is {name}, its workspace is {workspace}/ and its gate record is {workspace}/gates.md.",
        f"First run: python3 {SKILL}/scripts/gate.py {workspace}/gates.md",
    ]
    if not gates["consistent"]:
        lines.append("The script reports a problem with the record. Settle that before anything else.")
    elif gates["open"]:
        row = next(r for r in gates["rows"] if r["number"] == gates["open"])
        lines.append(f"The open gate is gate {gates['open']} ({row['name']}). Start there.")
        if row["skill"]:
            lines.append(f"Then read {row['skill']}, the skill for this gate. "
                         "Read the skill of each later gate when you reach it.")
    else:
        lines.append("All gates are passed. Ask me what has changed since.")
    lines.append(f"The task package belongs in {workspace}/{name}/.")
    if source:
        lines.append(f"My original project is in {source['path']}. Read it, but never change anything there.")
    if budget:
        lines.append(f"My budget for paid model runs and GPU use in this session: {budget}. "
                     "Within it, work on without asking again.")
    else:
        lines.append("I have not set a budget: agree on one with me before the first run that costs money.")
    lines.append("Do not push anything to GitHub. I do that from the workbench.")
    return "\n".join(lines)


def remove_tree(path):
    if path.is_symlink():
        path.unlink()
    elif path.exists():
        shutil.rmtree(path)
