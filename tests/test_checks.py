import sys

from rabdiag import checks


def test_python_check_current_version_ok():
    result = checks.check_python()
    assert result["status"] == checks.OK
    assert result["version"].startswith(str(sys.version_info.major))


def test_python_check_fails_for_future_version():
    assert checks.check_python(min_version=(99, 0))["status"] == checks.FAIL


def test_disk_check_returns_numbers(tmp_path):
    result = checks.check_disk(str(tmp_path))
    assert result["total_gb"] > 0
    assert 0 <= result["free_percent"] <= 100


def test_disk_thresholds(tmp_path):
    assert checks.check_disk(str(tmp_path), warn_percent=101, fail_percent=0)["status"] == checks.WARN
    assert checks.check_disk(str(tmp_path), warn_percent=101, fail_percent=101)["status"] == checks.FAIL


def test_env_masks_sensitive_values():
    env = {"PATH": "/bin", "API_TOKEN": "supersecret"}
    result = checks.check_env(["PATH", "API_TOKEN", "MISSING"], environ=env)
    assert result["variables"]["API_TOKEN"] == "***hidden***"
    assert result["variables"]["MISSING"] is None
    assert "MISSING" in result["missing"]


def test_env_warns_without_path():
    assert checks.check_env(["PATH"], environ={})["status"] == checks.WARN


def test_tools_missing_required_fails():
    tools = {"definitely-not-installed": ["definitely-not-installed", "--version"]}
    result = checks.check_tools(tools, required=("definitely-not-installed",))
    assert result["status"] == checks.FAIL


def test_tools_missing_optional_warns():
    tools = {
        "python": [sys.executable, "--version"],
        "nope": ["nope-tool-xyz", "--version"],
    }
    result = checks.check_tools(tools, required=())
    assert result["status"] == checks.WARN
    assert result["missing_optional"] == ["nope"]


def test_overall_status_priority():
    assert checks.overall_status([{"status": "OK"}, {"status": "WARN"}]) == "WARN"
    assert checks.overall_status([{"status": "WARN"}, {"status": "FAIL"}]) == "FAIL"
    assert checks.overall_status([{"status": "OK"}]) == "OK"
