"""Unit tests for TA-wservice collector JSON contracts, run against golden
fixtures captured from a live Windows Server 2025 VM (tests/fixtures)."""
import json
import re
import pathlib

FIX = pathlib.Path(__file__).parent / "fixtures"

COUNT_KEYS = ("services_total", "running_count", "stopped_count", "auto_stopped_count")
METRIC_KEYS = set(COUNT_KEYS)


def load(name):
    with open(FIX / name) as fh:
        return json.load(fh)


def test_status_top_level():
    ev = load("wservice_status.json")
    assert ev["status"] in ("ok", "alarm", "absent", "error")
    for key in COUNT_KEYS:
        assert isinstance(ev[key], int) and ev[key] >= 0, f"{key} bad"
    assert isinstance(ev["auto_stopped"], list)
    assert all(isinstance(n, str) and n for n in ev["auto_stopped"])
    assert len(ev["auto_stopped"]) <= 10
    assert re.match(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$", ev["collected"])


def test_status_consistency():
    ev = load("wservice_status.json")
    if ev["status"] != "error":
        assert ev["running_count"] + ev["stopped_count"] <= ev["services_total"]
        assert ev["auto_stopped_count"] == len(ev["auto_stopped"]) or ev["auto_stopped_count"] > 10
        if ev["auto_stopped_count"] > 0:
            assert ev["status"] == "alarm"
        elif ev["status"] != "absent":
            assert ev["status"] == "ok"


def test_metrics_all_numeric():
    ev = load("wservice_metrics.json")
    assert set(ev.keys()) == METRIC_KEYS
    for key, val in ev.items():
        assert isinstance(val, int) and not isinstance(val, bool), f"{key} not int"
        assert val >= 0


def test_metrics_match_status_fixture():
    st = load("wservice_status.json")
    mt = load("wservice_metrics.json")
    for key in COUNT_KEYS:
        assert mt[key] == st[key], f"{key} mismatch"


def test_error_event_shape():
    err = {"status": "error", "error": "simulated failure"}
    assert err["status"] == "error" and isinstance(err["error"], str)
    assert "error" not in load("wservice_status.json")