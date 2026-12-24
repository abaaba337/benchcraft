"""Read and write files inside one task workspace, and nowhere else.

Every path is walked one folder at a time from the workspace without following symbolic links,
so neither `..` nor a link can lead out, even if a link is created while a request runs.
"""
import hashlib
import os
import secrets
import stat

from .errors import Refused

MAX_TEXT = 1_000_000
MAX_ENTRIES = 2_000
READ_ONLY_TOP = "source"  # The clone of the user's own project


def split(path):
    parts = [p for p in path.split("/") if p]
    if path.startswith("/") or "\0" in path or "\\" in path or any(p in (".", "..") for p in parts):
        raise Refused("path_outside", status=403)
    if any(p.lower() == ".git" for p in parts):
        raise Refused("path_git", status=403)
    return parts


def _open_folder(root, parts):
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    try:
        folder = os.open(root, flags)
    except OSError as error:
        raise Refused("file_missing", status=404) from error
    for part in parts:
        try:
            deeper = os.open(part, flags, dir_fd=folder)
        except FileNotFoundError as error:
            raise Refused("file_missing", status=404) from error
        except OSError as error:  # A link, or not a folder
            raise Refused("path_outside", status=403) from error
        finally:
            os.close(folder)
        folder = deeper
    return folder


def _digest(data):
    return hashlib.sha256(data).hexdigest()


def list_folder(root, path):
    folder = _open_folder(root, split(path))
    entries = []
    try:
        with os.scandir(folder) as scan:
            for entry in scan:
                if entry.name in (".git", "__pycache__") or entry.name.startswith(".workbench"):
                    continue
                info = entry.stat(follow_symlinks=False)
                kind = ("link" if stat.S_ISLNK(info.st_mode) else "folder" if stat.S_ISDIR(info.st_mode)
                        else "file" if stat.S_ISREG(info.st_mode) else "other")
                entries.append({"name": entry.name, "type": kind, "size": info.st_size})
    finally:
        os.close(folder)
    entries.sort(key=lambda e: (e["type"] != "folder", e["name"].lower()))
    return {"path": path, "entries": entries[:MAX_ENTRIES], "more": len(entries) > MAX_ENTRIES}


def _read(folder, name):
    try:
        handle = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=folder)
    except FileNotFoundError:
        return None, None
    except OSError as error:
        raise Refused("path_outside", status=403) from error
    with os.fdopen(handle, "rb") as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode):
            raise Refused("not_text")
        if info.st_size > MAX_TEXT:
            raise Refused("file_large")
        return stream.read(MAX_TEXT + 1), stat.S_IMODE(info.st_mode)


def _parts_of_file(path):
    parts = split(path)
    if not parts:
        raise Refused("file_missing", status=404)
    return parts


def read_text(root, path):
    parts = _parts_of_file(path)
    folder = _open_folder(root, parts[:-1])
    try:
        data, _ = _read(folder, parts[-1])
    finally:
        os.close(folder)
    if data is None:
        raise Refused("file_missing", status=404)
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as error:
        raise Refused("not_text") from error
    if "\0" in text:
        raise Refused("not_text")
    return {"path": path, "text": text, "version": _digest(data),
            "readOnly": parts[0] == READ_ONLY_TOP}


def write_text(root, path, text, version):
    """Save a file. `version` is what the page loaded, or None for a new file."""
    parts = _parts_of_file(path)
    if parts[0] == READ_ONLY_TOP:
        raise Refused("source_read_only", status=403)
    if parts[0].startswith(".workbench"):
        raise Refused("path_outside", status=403)
    data = text.encode("utf-8")
    if len(data) > MAX_TEXT:
        raise Refused("file_large")
    folder = _open_folder(root, parts[:-1])
    temporary = f".workbench-{secrets.token_hex(6)}"
    try:
        current, mode = _read(folder, parts[-1])
        if version is None and current is not None:
            raise Refused("file_exists", status=409)
        if version is not None and (current is None or _digest(current) != version):
            raise Refused("file_changed", status=409)
        handle = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                         0o644 if mode is None else mode, dir_fd=folder)
        try:
            with os.fdopen(handle, "wb") as stream:
                stream.write(data)
                if mode is not None:
                    os.fchmod(stream.fileno(), mode)
            os.replace(temporary, parts[-1], src_dir_fd=folder, dst_dir_fd=folder)
        except BaseException:
            os.unlink(temporary, dir_fd=folder)
            raise
    finally:
        os.close(folder)
    return {"path": path, "version": _digest(data)}


def list_choices(path):
    """Subfolders of any folder of the user, by name only, to pick a project to import."""
    start = os.path.realpath(os.path.expanduser(path or "~"))
    try:
        names = sorted((e.name for e in os.scandir(start) if e.is_dir() and not e.name.startswith(".")),
                       key=str.lower)
    except OSError as error:
        raise Refused("folder_unreadable") from error
    return {"path": start, "parent": os.path.dirname(start), "folders": names[:MAX_ENTRIES]}
