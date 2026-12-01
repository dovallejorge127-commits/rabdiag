"""Diagnostic checks. Each check returns a dict with a status of OK, WARN or FAIL."""

import os
import platform
import shutil
import subprocess
import sys

OK, WARN, FAIL = "OK", "WARN", "FAIL"

MIN_PYTHON = (3, 8)
DISK_WARN_PERCENT = 10.0   # warn when free space is below this percentage
DISK_FAIL_PERCENT = 3.0    # fail when free space is below this percentage

SENSITIVE_MARKERS = ("TOKEN", "KEY", "SECRET", "PASSWORD", "PASSWD", "CREDENTIAL")
DEFAULT_ENV_VARS = ("PATH", "HOME", "USER", "SHELL", "LANG", "VIRTUAL_ENV", "PYTHONPATH")

DEFAULT_TOOLS = {
    "git": ["git", "--version"],
    "pip": [sys.executable, "-m", "pip", "--version"],
    "python3": ["python3", "--version"],
    "node": ["node", "--version"],
    "docker": ["docker", "--version"],
    "make": ["make", "--version"],
    "gcc": ["gcc", "--version"],
    "curl": ["curl", "--version"],
}
# Tools that must exist for the overall result to be OK.
REQUIRED_TOOLS = ("git", "pip")


def check_python(min_version=MIN_PYTHON):
    version = sys.version_info[:3]
    status = OK if version[:2] >= tuple(min_version) else FAIL
    return {
        "name": "python",
        "status": status,
        "version": ".".join(map(str, version)),
        "implementation": platform.python_implementation(),
        "executable": sys.executable,
        "platform": platform.platform(),
        "in_virtualenv": sys.prefix != getattr(sys, "base_prefix", sys.prefix),
        "message": (
            "Python version is supported"
            if status == OK
            else "Python %s+ is required" % ".".join(map(str, min_version))
        ),
    }


def check_disk(path=None, warn_percent=DISK_WARN_PERCENT, fail_percent=DISK_FAIL_PERCENT):
    path = path or os.path.abspath(os.sep)
    usage = shutil.disk_usage(path)
    free_percent = round(usage.free / usage.total * 100, 1) if usage.total else 0.0
    if free_percent < fail_percent:
        status = FAIL
    elif free_percent < warn_percent:
        status = WARN
    else:
        status = OK
    gb = 1024 ** 3
    return {
        "name": "disk",
        "status": status,
        "path": path,
        "total_gb": round(usage.total / gb, 2),
        "used_gb": round(usage.used / gb, 2),
        "free_gb": round(usage.free / gb, 2),
        "free_percent": free_percent,
        "message": "%.1f%% free" % free_percent,
    }


def is_sensitive(name):
    upper = name.upper()
    return any(marker in upper for marker in SENSITIVE_MARKERS)


def check_env(names=None, environ=None):
    """Report selected environment variables. Sensitive values are always masked."""
    environ = os.environ if environ is None else environ
    names = list(names) if names else list(DEFAULT_ENV_VARS)
    variables = {}
    for name in names:
        if name not in environ:
            variables[name] = None
        elif is_sensitive(name):
            variables[name] = "***hidden***"
        else:
            variables[name] = environ[name]
    missing = [n for n, v in variables.items() if v is None]
    status = WARN if "PATH" in missing else OK
    return {
        "name": "environment",
        "status": status,
        "total_variables": len(environ),
        "variables": variables,
        "missing": missing,
        "message": "%d of %d requested variables set" % (len(names) - len(missing), len(names)),
    }


def _tool_version(command, timeout=5):
    try:
        proc = subprocess.run(
            command, capture_output=True, text=True, timeout=timeout, check=False
        )
    except (OSError, subprocess.SubprocessError):
        return None
    output = (proc.stdout or proc.stderr or "").strip()
    return output.splitlines()[0] if output else None


def check_tools(tools=None, required=REQUIRED_TOOLS):
    tools = tools or DEFAULT_TOOLS
    found = {}
    for name, command in tools.items():
        path = shutil.which(command[0]) if command[0] != sys.executable else sys.executable
        found[name] = {
            "installed": path is not None,
            "path": path,
            "version": _tool_version(command) if path else None,
        }
    missing_required = [t for t in required if t in found and not found[t]["installed"]]
    missing_optional = [
        t for t, info in found.items() if not info["installed"] and t not in required
    ]
    if missing_required:
        status = FAIL
    elif missing_optional:
        status = WARN
    else:
        status = OK
    return {
        "name": "tools",
        "status": status,
        "tools": found,
        "missing_required": missing_required,
        "missing_optional": missing_optional,
        "message": "%d of %d tools installed"
        % (sum(1 for i in found.values() if i["installed"]), len(found)),
    }


def overall_status(results):
    statuses = [r["status"] for r in results]
    if FAIL in statuses:
        return FAIL
    if WARN in statuses:
        return WARN
    return OK


def run_all(disk_path=None, env_names=None):
    return [
        check_python(),
        check_disk(disk_path),
        check_env(env_names),
        check_tools(),
    ]
