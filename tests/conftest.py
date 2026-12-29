"""Keep pytest offline and away from application records, even with a local .env."""
import json
import os

import pytest

os.environ.pop("VYAPAAR_OPERATOR_PASSWORD", None)
os.environ.update(IBM_WATSONX_APIKEY="", IBM_WATSONX_PROJECT_ID="", ENABLE_OFFLINE_SIMULATION="true")

from backend.vendor_store import DEFAULT_VENDORS, vendor_store


@pytest.fixture(autouse=True)
def isolated_store(tmp_path, monkeypatch):
    path = tmp_path / "vendors.json"
    path.write_text(json.dumps(DEFAULT_VENDORS), encoding="utf-8")
    monkeypatch.setattr(vendor_store, "path", path)
    return path
