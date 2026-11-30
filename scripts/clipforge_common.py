"""Shared helpers for ClipForge scripts.

Standard library only. Every subprocess call in this project goes through
run_command() with an argument array — never shell=True, never a
string-concatenated command.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path


def run_command(args, timeout=None):
    """Run a command given as an argument list.

    Returns (returncode, stdout, stderr). Raises ValueError if args is not
    a non-empty list of strings. Never uses a shell.
    """
    if not isinstance(args, list) or not args:
        raise ValueError("args must be a non-empty list")
    if not all(isinstance(a, str) for a in args):
        raise ValueError("all command arguments must be strings")
    proc = subprocess.run(
        args, capture_output=True, text=True, timeout=timeout
    )
    return proc.returncode, proc.stdout, proc.stderr


def which(tool):
    """Return the resolved path of a tool, or None."""
    return shutil.which(tool)


def tool_version(tool, version_args=("--version",)):
    """Return the first line of a tool's version output, or None.

    Some ffmpeg builds print the version to stderr and/or exit non-zero
    for --version, so output is read from stdout first, then stderr, and
    the exit code is not required to be 0.
    """
    path = which(tool)
    if not path:
        return None
    try:
        _rc, out, err = run_command([path, *version_args], timeout=15)
    except (subprocess.SubprocessError, OSError):
        return None
    text = (out or err or "").strip()
    if not text:
        return None
    return text.splitlines()[0]


def load_json(path):
    """Load a JSON file. Raises FileNotFoundError / json.JSONDecodeError."""
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def save_json(data, path):
    """Write data as indented JSON. Creates parent directories."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)
        fh.write("\n")


def validate_path(path, must_exist=True, allowed_suffixes=None):
    """Resolve a path and validate it.

    Returns the resolved Path. Raises ValueError for empty paths,
    FileNotFoundError when must_exist and the file is missing, and
    ValueError for a disallowed suffix.
    """
    if not path or not str(path).strip():
        raise ValueError("path must not be empty")
    resolved = Path(path).expanduser().resolve()
    if must_exist and not resolved.exists():
        raise FileNotFoundError(f"file not found: {resolved}")
    if allowed_suffixes is not None:
        if resolved.suffix.lower() not in allowed_suffixes:
            raise ValueError(
                f"unsupported file type '{resolved.suffix}'; "
                f"allowed: {sorted(allowed_suffixes)}"
            )
    return resolved


def ffmpeg_escape(text):
    """Escape a value for safe use inside an ffmpeg filter argument.

    ffmpeg filter arguments treat : ' \\ specially. This escapes them so a
    user-supplied path or text cannot break out of a filter argument.
    """
    return (
        str(text)
        .replace("\\", "\\\\")
        .replace("'", "\\'")
        .replace(":", "\\:")
    )


def eprint(*args, **kwargs):
    print(*args, file=sys.stderr, **kwargs)


def env_info():
    """Basic host information (no secrets)."""
    import platform

    return {
        "python": sys.version.split()[0],
        "platform": platform.system(),
        "platform_release": platform.release(),
        "machine": platform.machine(),
        "cpu_count": os.cpu_count(),
    }
