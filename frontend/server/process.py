"""Run local commands. Always argument lists, never a shell string."""
import os
import shutil
import subprocess
from pathlib import Path


def child_env(**extra):
    """The user's own environment, for commands the user starts."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_") or k == "GIT_SSH_COMMAND"}
    # The official installers put the CLIs here, and a shell opened earlier may not have it on PATH
    local_bin = str(Path.home() / ".local" / "bin")
    paths = env.get("PATH", os.defpath).split(os.pathsep)
    if local_bin not in paths:
        paths.insert(0, local_bin)
    env["PATH"] = os.pathsep.join(paths)
    env.update(extra)
    return env


def find(program):
    return shutil.which(program, path=child_env()["PATH"])


def capture(argv, timeout=30, cwd=None, env=None):
    """Return (exit status, stdout, stderr). Status is None if it did not start or timed out."""
    try:
        done = subprocess.run(argv, cwd=cwd, env=env or child_env(), stdin=subprocess.DEVNULL,
                              capture_output=True, timeout=timeout, encoding="utf-8", errors="replace")
    except subprocess.TimeoutExpired:
        return None, "", f"{argv[0]}: no answer after {timeout} s"
    except OSError as error:
        return None, "", str(error)
    return done.returncode, done.stdout, done.stderr
