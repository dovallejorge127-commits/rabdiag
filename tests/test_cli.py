import json

import pytest

from rabdiag import cli


def test_json_output_is_valid(capsys):
    code = cli.main(["--format", "json"])
    report = json.loads(capsys.readouterr().out)
    assert report["tool"] == "rabdiag"
    assert {c["name"] for c in report["checks"]} == {"python", "disk", "environment", "tools"}
    assert code in (0, 1, 2)


def test_text_output(capsys):
    cli.main([])
    out = capsys.readouterr().out
    assert "diagnostics report" in out
    assert "Overall:" in out


def test_output_file(tmp_path):
    target = tmp_path / "report.json"
    cli.main(["--format", "json", "-o", str(target)])
    assert json.loads(target.read_text())["tool"] == "rabdiag"


def test_invalid_option_returns_usage_code():
    with pytest.raises(SystemExit) as exc:
        cli.main(["--format", "xml"])
    assert exc.value.code == cli.EXIT_USAGE


def test_missing_events_file_returns_usage_code(capsys):
    assert cli.main(["--events", "/no/such/file.json"]) == cli.EXIT_USAGE


def test_events_jsonl(tmp_path, capsys):
    f = tmp_path / "events.jsonl"
    f.write_text('{"level": "info", "type": "boot"}\n{"level": "error", "type": "disk"}\n')
    cli.main(["--events", str(f), "--format", "json"])
    report = json.loads(capsys.readouterr().out)
    events = [c for c in report["checks"] if c["name"] == "events"][0]
    assert events["total"] == 2
    assert events["status"] == "WARN"


def test_events_json_array(tmp_path, capsys):
    f = tmp_path / "events.json"
    f.write_text(json.dumps({"events": [{"severity": "info", "event": "start"}]}))
    cli.main(["--events", str(f), "--format", "json"])
    report = json.loads(capsys.readouterr().out)
    events = [c for c in report["checks"] if c["name"] == "events"][0]
    assert events["total"] == 1 and events["status"] == "OK"
