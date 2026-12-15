"""Contract tests for the TA-wservice hourly license beacon payload (golden
fixture captured from the live Windows forwarder)."""
import json
import pathlib

FIX = pathlib.Path(__file__).parent / "fixtures"
ALLOWED_STATUS = ("unconfigured", "disabled", "active", "invalid", "unreachable", "error")


def load():
    with open(FIX / "wservice_license_beacon.json") as fh:
        return json.load(fh)


def test_beacon_envelope():
    ev = load()
    assert isinstance(ev["time"], int) and ev["time"] > 0
    assert ev["status"] in ALLOWED_STATUS
    assert ev["app"] == "TA-wservice"
    assert isinstance(ev.get("message", ""), str)


def test_beacon_never_leaks_key_material():
    ev = load()
    assert "key" not in ev
    assert "api_base" not in ev