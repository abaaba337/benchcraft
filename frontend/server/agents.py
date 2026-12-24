"""The three command-line agents. Each runs as its maker ships it, with the user's own sign-in.

Nothing here reads, stores or passes on credentials. Whether the user is signed in comes from the
exit status of the CLI's own status command; its output is thrown away unread.
"""
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor

from .errors import Refused
from .process import capture, child_env, find

AGENTS = {
    "claude": {
        "name": "Claude Code", "command": "claude",
        "start": lambda prompt: ["claude", prompt],
        "login": ["claude", "auth", "login"], "status": ["claude", "auth", "status"],
        "install": "curl -fsSL https://claude.ai/install.sh | bash",
        "docs": "https://code.claude.com/docs/en/setup",
    },
    "codex": {
        "name": "Codex", "command": "codex",
        "start": lambda prompt: ["codex", prompt],
        "login": ["codex", "login"], "status": ["codex", "login", "status"],
        "install": "curl -fsSL https://chatgpt.com/codex/install.sh | sh",
        "docs": "https://learn.chatgpt.com/docs/codex/cli",
    },
    "antigravity": {
        "name": "Antigravity", "command": "agy",
        "start": lambda prompt: ["agy", "-i", prompt],
        "login": ["agy", "login"], "status": ["agy", "login", "--status"],
        "install": "curl -fsSL https://antigravity.google/cli/install.sh | bash",
        "docs": "https://antigravity.google/docs/cli/install",
    },
}


def get(agent):
    if agent not in AGENTS:
        raise Refused("agent_unknown")
    return AGENTS[agent]


def _signed_in(argv):
    try:
        return subprocess.run(argv, env=child_env(), stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL, timeout=15).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def _detect(item):
    key, agent = item
    path = find(agent["command"])
    status, output, _ = capture([agent["command"], "--version"], timeout=15) if path else (None, "", "")
    return {
        "id": key, "name": agent["name"], "command": agent["command"], "installed": status == 0,
        "version": output.strip().splitlines()[0][:80] if status == 0 and output.strip() else "",
        # In WSL, a program found on a Windows drive is the Windows copy
        "windowsCopy": bool(path and re.match(r"/mnt/[a-z]/", path)),
        "signedIn": status == 0 and _signed_in(agent["status"]),
        "install": agent["install"], "docs": agent["docs"],
    }


def detect():
    with ThreadPoolExecutor(len(AGENTS)) as pool:
        return list(pool.map(_detect, AGENTS.items()))
