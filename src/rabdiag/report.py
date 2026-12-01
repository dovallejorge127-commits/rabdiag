"""Human-readable and JSON report rendering."""

import json
from datetime import datetime, timezone

from . import __version__
from .checks import overall_status

ICONS = {"OK": "[ OK ]", "WARN": "[WARN]", "FAIL": "[FAIL]"}


def build_report(results):
    return {
        "tool": "rabdiag",
        "version": __version__,
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "overall_status": overall_status(results),
        "checks": results,
    }


def to_json(report):
    return json.dumps(report, indent=2, sort_keys=False)


def to_text(report):
    lines = [
        "rabdiag %s - diagnostics report" % report["version"],
        "Generated: %s" % report["generated_at"],
        "=" * 60,
    ]
    for check in report["checks"]:
        lines.append("%s %s - %s" % (ICONS[check["status"]], check["name"], check["message"]))
        name = check["name"]
        if name == "python":
            lines.append("       version:    %s (%s)" % (check["version"], check["implementation"]))
            lines.append("       executable: %s" % check["executable"])
            lines.append("       virtualenv: %s" % ("yes" if check["in_virtualenv"] else "no"))
        elif name == "disk":
            lines.append(
                "       %s: %.2f GB free of %.2f GB"
                % (check["path"], check["free_gb"], check["total_gb"])
            )
        elif name == "environment":
            for key, value in check["variables"].items():
                shown = "(not set)" if value is None else value
                if len(shown) > 70:
                    shown = shown[:67] + "..."
                lines.append("       %s=%s" % (key, shown))
        elif name == "tools":
            for tool, info in check["tools"].items():
                if info["installed"]:
                    lines.append("       + %-8s %s" % (tool, info["version"] or "installed"))
                else:
                    lines.append("       - %-8s not found" % tool)
        elif name == "events":
            lines.append("       by level: %s" % check["by_level"])
            lines.append("       by type:  %s" % check["by_type"])
    lines.append("=" * 60)
    lines.append("Overall: %s" % report["overall_status"])
    return "\n".join(lines)
