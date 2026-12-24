"""The review sandbox of the last gate. Its script does the review and decides; this only asks it."""
import json
import re
import shutil
import sys
import tomllib

from .errors import Refused
from .process import capture

SETTINGS = "review.toml"


class Review:
    def __init__(self, paths, tasks):
        self.paths, self.tasks = paths, tasks

    def _skill(self, name):
        """The folder of the last gate's skill, as the gate record names it."""
        rows = self.tasks.gates(name)["rows"]
        entry = rows[-1]["skill"] if rows else None
        folder = (self.paths.repo / entry).parent if entry else None
        if not folder or not (folder / "scripts" / "sandbox.py").is_file():
            raise Refused("sandbox_missing")
        return folder

    def _command(self, name, action, *more):
        folder = self.tasks.folder(name)
        argv = [sys.executable, str(self._skill(name) / "scripts" / "sandbox.py"), action,
                str(self.tasks.package(name)), "--out", str(folder / "review")]
        if (folder / SETTINGS).is_file():
            argv += ["--config", str(folder / SETTINGS)]
        return argv + list(more)

    def submit_command(self, name, scope):
        if scope not in ("mechanical", "full"):
            raise Refused("bad_request")
        return self._command(name, "submit", *(["--approve-cost"] if scope == "full" else ["--only", "mechanical"]))

    def own_settings(self, name):
        """Give the task its own copy of the review settings. Returns its path in the workspace."""
        own = self.tasks.folder(name) / SETTINGS
        if not own.exists() and not own.is_symlink():
            shutil.copyfile(self._skill(name) / "templates" / SETTINGS, own)
        return SETTINGS

    def planned_runs(self, name):
        """How often agents work on the task in a full review, from its settings."""
        own = self.tasks.folder(name) / SETTINGS
        try:
            used = own if own.is_file() else self._skill(name) / "templates" / SETTINGS
            settings = tomllib.loads(used.read_text(encoding="utf-8"))
            return sum(len(settings[part]["agents"]) * settings[part]["samples"] for part in ("trials", "attack"))
        except (OSError, ValueError, KeyError, TypeError) as error:
            raise Refused("review_settings", detail=f"{type(error).__name__}: {error}") from error

    def _status(self, name):
        """Ask the sandbox about the package as it is now. Status 0 means that this version is accepted."""
        return capture(self._command(name, "status"), timeout=120, cwd=self.tasks.folder(name))

    def state(self, name):
        try:
            report = json.loads((self.tasks.folder(name) / "review" / "report.json").read_text(encoding="utf-8"))
            stages = [{"name": str(s["name"]), "status": str(s["status"]), "summary": str(s.get("summary", "")),
                       "findings": [str(f) for f in s.get("findings", [])]} for s in report["stages"]]
            verdict, digest = str(report["verdict"]), str(report["digest"])
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            return {"verdict": None, "stages": [], "accepted": False, "current": True}
        if not self.tasks.packages(name):
            return {"verdict": verdict, "stages": stages, "accepted": False, "current": False}
        status, output, _ = self._status(name)
        seen = re.search(r"\(package (\w+)\)", output)
        return {"verdict": verdict, "stages": stages, "accepted": status == 0,
                "current": bool(seen) and digest.startswith(seen[1])}

    def require_accepted(self, name):
        status, _, errors = self._status(name)
        if status != 0:
            raise Refused("not_accepted", status=409, detail=errors.strip() if status in (None, 2) else "")
