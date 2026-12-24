"""Where things are in the repository."""
import os
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
# The core skill, relative to the repository, as agents see it. The other skills are named in the gate record.
SKILL = "skill/00-tbs-development"


class Paths:
    """The repository root is a parameter so that tests can use a copy."""

    def __init__(self, repo=REPO):
        self.repo = Path(os.path.realpath(repo))
        self.benchmark = self.repo / "benchmark"
        self.gate_script = self.repo / SKILL / "scripts" / "gate.py"
        self.check_script = self.repo / SKILL / "scripts" / "run_checks.sh"
        self.gate_template = self.repo / SKILL / "templates" / "gates.md"
        self.upstream = self.repo / "dependency" / "upstream"
        self.fetch_upstream = self.repo / "dependency" / "fetch_upstream.sh"

    def upstream_ready(self):
        return (self.upstream / "ci_checks").is_dir() and (self.upstream / "rubrics").is_dir()
