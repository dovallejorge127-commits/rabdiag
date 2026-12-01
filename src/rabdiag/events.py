"""Optional analysis of diagnostic event files (JSON array or JSON Lines)."""

import json
from collections import Counter

LEVEL_KEYS = ("level", "severity", "status")
TYPE_KEYS = ("type", "event", "event_type", "name", "category")


def load_events(path):
    with open(path, "r", encoding="utf-8") as handle:
        text = handle.read().strip()
    if not text:
        return []
    try:
        data = json.loads(text)
        if isinstance(data, dict):
            for key in ("events", "items", "data"):
                if isinstance(data.get(key), list):
                    return data[key]
            return [data]
        return data if isinstance(data, list) else [data]
    except json.JSONDecodeError:
        events = []
        for number, line in enumerate(text.splitlines(), 1):
            line = line.strip()
            if not line:
                continue
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError("invalid JSON on line %d: %s" % (number, exc))
        return events


def _first(event, keys):
    for key in keys:
        if isinstance(event, dict) and key in event:
            return str(event[key])
    return "unknown"


def summarize_events(events):
    levels = Counter(_first(e, LEVEL_KEYS).lower() for e in events)
    types = Counter(_first(e, TYPE_KEYS) for e in events)
    has_errors = any(level in ("error", "critical", "fatal", "fail", "failed") for level in levels)
    return {
        "name": "events",
        "status": "WARN" if has_errors else "OK",
        "total": len(events),
        "by_level": dict(levels),
        "by_type": dict(types),
        "message": "%d events analysed" % len(events),
    }
