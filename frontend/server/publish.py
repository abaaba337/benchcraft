"""Commit an accepted package and push it to a GitHub repository of the user's own.

All git commands name that clone's own .git folder, so they can never act on this repository.
Nothing is forced, and nothing is sent before the user has seen where it goes.
"""
import re
import secrets
import shutil

from .errors import Refused
from .process import capture, child_env
from .tasks import GIT_PROTOCOLS, check_git_url, remove_tree

MAX_DIFF = 400_000


def github_name(url):
    """owner/repository of a GitHub address, or None."""
    found = re.fullmatch(r"(?:https://github\.com/|ssh://git@github\.com/|git@github\.com:)"
                         r"([\w.-]+)/([\w.-]+?)(?:\.git)?/?", url, re.IGNORECASE)
    return f"{found[1]}/{found[2]}" if found else None


def _same_repository(a, b):
    def plain(url):
        return (github_name(url) or re.sub(r"(\.git)?/*$", "", url)).lower()
    return plain(a) == plain(b)


# This project under its present and its former name: GitHub redirects the old address.
THIS_PROJECT = ("https://github.com/abaaba337/flow2bench", "https://github.com/abaaba337/benchcraft")


class Publish:
    def __init__(self, paths, tasks, review, sessions):
        self.paths, self.tasks, self.review, self.sessions = paths, tasks, review, sessions
        self._plans = {}

    def _clone(self, name):
        return self.tasks.folder(name) / "repository"

    def _command(self, name, *args):
        clone = self._clone(name)
        return ["git", f"--git-dir={clone / '.git'}", f"--work-tree={clone}", *args]

    def _git(self, name, *args, ok=(0,)):
        clone = self._clone(name)
        git = clone / ".git"
        if clone.is_symlink() or git.is_symlink() or not git.is_dir():
            raise Refused("clone_missing", status=409)
        status, output, errors = capture(self._command(name, *args), timeout=180, cwd=clone,
                                         env=child_env(GIT_TERMINAL_PROMPT="0", **GIT_PROTOCOLS))
        if status not in ok:
            raise Refused("git_failed", detail=(errors or output).strip())
        return output.strip("\n")

    def _try(self, name, *args):
        try:
            return self._git(name, *args)
        except Refused:
            return ""

    def _commit_of(self, name, ref):
        return self._try(name, "rev-parse", "--verify", "-q", ref)

    def _require(self, name):
        self.tasks.require_gates(name)
        self.review.require_accepted(name)

    # The repository

    def _refuse_this_repository(self, url):
        """Reference solutions and hidden data must never reach the history of this repository."""
        _, remotes, _ = capture(["git", "remote", "-v"], cwd=self.paths.repo)
        lines = [line.split() for line in remotes.splitlines()]
        own = [*THIS_PROJECT, *(line[1] for line in lines if len(line) > 1)]
        if any(_same_repository(url, address) for address in own):
            raise Refused("repository_is_this")

    def clone(self, name, url):
        url = check_git_url(url)
        self._refuse_this_repository(url)
        if self._clone(name).exists():
            raise Refused("clone_exists", status=409)
        record = self.tasks.record(name)
        record.pop("branch", None)
        self.tasks.save_record(name, {**record, "repository": url})
        return self.sessions.start(["git", "clone", "--progress", "--", url, str(self._clone(name))],
                                   self.tasks.folder(name), name, "clone", "clone",
                                   env=GIT_PROTOCOLS, alone="clone_running")

    def _check_remote(self, name):
        """The push goes to the address the user entered, or nowhere."""
        url = self._git(name, "config", "--get-all", "remote.origin.url", ok=(0, 1))
        push_url = self._git(name, "config", "--get-all", "remote.origin.pushurl", ok=(0, 1))
        if url != self.tasks.record(name).get("repository") or push_url:
            raise Refused("remote_changed", status=409)
        target = self._git(name, "remote", "get-url", "--push", "origin")
        self._refuse_this_repository(target)
        return target

    def _unpushed(self, name, branch):
        """The range of commits that the remote does not have on this branch."""
        for base in (f"refs/remotes/origin/{branch}", "refs/remotes/origin/HEAD"):
            if self._commit_of(name, base):
                return f"{base}..refs/heads/{branch}"
        return f"refs/heads/{branch}"  # The remote repository is empty

    def state(self, name):
        record = self.tasks.record(name)
        busy = self.sessions.running("clone", name) or self.sessions.running("push", name)
        url = record.get("repository")
        result = {"url": url, "cloned": False, "busy": busy.id if busy else None, "branch": "main",
                  "commits": [], "pushed": False, "page": None, "author": ""}
        if self.sessions.running("clone", name) or not self._try(name, "rev-parse", "--git-dir"):
            return result
        result["cloned"] = True
        default = (self._try(name, "symbolic-ref", "--short", "refs/remotes/origin/HEAD").removeprefix("origin/")
                   or self._try(name, "symbolic-ref", "--short", "HEAD") or "main")
        branch = result["branch"] = record.get("branch") or default
        who, mail = self._try(name, "config", "user.name"), self._try(name, "config", "user.email")
        result["author"] = f"{who} <{mail}>" if who and mail else ""
        head = self._commit_of(name, f"refs/heads/{branch}")
        if head and record.get("branch"):
            result["commits"] = self._try(name, "log", "--format=%h %s", self._unpushed(name, branch)).splitlines()
            result["pushed"] = head == self._commit_of(name, f"refs/remotes/origin/{branch}")
        if result["pushed"] and github_name(url or ""):
            result["page"] = f"https://github.com/{github_name(url)}"
        return result

    # The change

    def _prepare(self, name, branch):
        """Copy the package into the branch and stage it. Returns its folder in the repository."""
        if not self.state(name)["cloned"]:
            raise Refused("clone_missing", status=409)
        if (not isinstance(branch, str) or branch.startswith("-")
                or not self._try(name, "check-ref-format", "--branch", branch)):
            raise Refused("branch_name")
        package = self.tasks.package(name)
        if self._try(name, "symbolic-ref", "--short", "HEAD") != branch:
            if self._commit_of(name, f"refs/heads/{branch}"):
                self._git(name, "checkout", "-q", branch, "--")
            elif self._commit_of(name, "refs/remotes/origin/HEAD"):
                self._git(name, "checkout", "-q", "--no-track", "-b", branch, "refs/remotes/origin/HEAD")
            else:
                self._git(name, "symbolic-ref", "HEAD", f"refs/heads/{branch}")
        record = self.tasks.record(name)
        if record.get("branch") != branch:
            self.tasks.save_record(name, {**record, "branch": branch})
        target = self._clone(name) / package.name
        remove_tree(target)
        shutil.copytree(package, target, symlinks=True,
                        ignore=shutil.ignore_patterns("__pycache__", ".git", ".workbench*"))
        self._git(name, "add", "-A", "--", package.name)
        return package.name

    def _staged(self, name, inside):
        """Names exactly what is staged for the task folder."""
        return self._git(name, "ls-tree", "-d", self._git(name, "write-tree"), inside)

    def preview(self, name, branch):
        inside = self._prepare(name, branch)
        options = ["--cached", "--no-color", "--no-ext-diff"]
        diff = self._git(name, "diff", *options, "--", inside)
        ignored = self._git(name, "ls-files", "--others", "--ignored", "--exclude-standard", "--", inside)
        return {"folder": inside, "staged": self._staged(name, inside), "diff": diff[:MAX_DIFF],
                "cut": len(diff) > MAX_DIFF, "summary": self._git(name, "diff", *options, "--stat", "--", inside),
                "ignored": ignored.splitlines()[:50]}

    def commit(self, name, branch, message, staged):
        self._require(name)
        if not isinstance(message, str) or not message.strip():
            raise Refused("message_missing")
        inside = self._prepare(name, branch)
        if self._staged(name, inside) != staged:
            raise Refused("package_changed", status=409)
        if not self._git(name, "diff", "--cached", "--name-only", "--", inside):
            raise Refused("nothing_changed")
        if not self.state(name)["author"]:
            raise Refused("author_missing")
        self._git(name, "commit", "-m", message.strip(), "--", inside)
        return self.state(name)

    # The push

    def plan_push(self, name):
        """What would be pushed, and where. Nothing is sent yet."""
        self._require(name)
        target, state = self._check_remote(name), self.state(name)
        if not state["commits"]:
            raise Refused("nothing_to_push")
        branch = state["branch"]
        names = self._git(name, "log", "--name-only", "--format=", self._unpushed(name, branch))
        files = sorted(set(filter(None, names.splitlines())))
        own = self.tasks.package(name).name + "/"
        plan = secrets.token_hex(8)
        self._plans = {plan: (name, branch, self._commit_of(name, f"refs/heads/{branch}"), target)}
        return {"plan": plan, "target": target, "branch": branch, "commits": state["commits"],
                "files": len(files), "outside": [f for f in files if not f.startswith(own)][:50]}

    def push(self, plan):
        if plan not in self._plans:
            raise Refused("plan_expired", status=409)
        name, branch, head, target = self._plans.pop(plan)
        self._require(name)
        if self._check_remote(name) != target or self._commit_of(name, f"refs/heads/{branch}") != head:
            raise Refused("plan_expired", status=409)
        # In a terminal, so that git can ask for a password or a passphrase itself
        return self.sessions.start(
            self._command(name, "push", "--no-force", "--progress", "origin", f"{head}:refs/heads/{branch}"),
            self._clone(name), name, "push", "push", env=GIT_PROTOCOLS, alone="push_running")
