from concurrent.futures import ThreadPoolExecutor
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

from backend.config import settings
from backend.main import app, vyapaar_agent
from backend.vendor_store import VendorStore, StorageError, vendor_store

client = TestClient(app)


def test_unknown_vendor_and_product_never_change_records(isolated_store):
    original = isolated_store.read_bytes()
    vendor = vendor_store.get_all()[0]["id"]
    assert client.get("/api/vendors/missing").status_code == 404
    for key in ("missing", vendor):
        url = f"/api/vendors/{key}/products/missing"
        assert client.delete(url).status_code == 404
        assert client.post(url + "/toggle").status_code == 404
    assert isolated_store.read_bytes() == original


@pytest.mark.parametrize("invalid", ["{", "{}", "[null]"])
def test_corrupt_file_preserved(isolated_store, invalid):
    isolated_store.write_text(invalid)
    assert client.get("/api/health").status_code == 503
    with pytest.raises(StorageError):
        vendor_store.create({"name": "test"})
    assert isolated_store.read_text() == invalid


def test_replace_failure_leaves_original(isolated_store, monkeypatch):
    before = isolated_store.read_bytes()
    with monkeypatch.context() as patch:
        patch.setattr("backend.vendor_store.os.replace", Mock(side_effect=OSError("disk full")))
        with pytest.raises(StorageError):
            vendor_store.create({"name": "test"})
    assert isolated_store.read_bytes() == before
    assert not list(isolated_store.parent.glob("*.tmp"))


def test_concurrent_sales(isolated_store):
    vendor = vendor_store.get_all()[0]
    count = len(vendor["ledger"])

    def record(index):
        VendorStore(isolated_store).record_sale(vendor["id"], {"date": str(index)})

    with ThreadPoolExecutor(max_workers=6) as pool:
        list(pool.map(record, range(20)))
    ledger = vendor_store.get_by_id(vendor["id"])["ledger"]
    assert len(ledger) == count + 20
    assert {entry["date"] for entry in ledger[:20]} == {str(i) for i in range(20)}


def test_strict_mode(monkeypatch):
    monkeypatch.setattr(settings, "ENABLE_OFFLINE_SIMULATION", False)
    health = client.get("/api/health")
    assert health.status_code == 503
    assert health.json()["inference_mode"] == "unavailable"
    response = client.post("/api/analyze", json={
        "query": "Pricing for apples", "location": "Pune", "commodity": "Apple",
        "vendor_name": "Test", "language": "en",
    })
    assert response.status_code == 503


def test_provider_failure_and_recovery(monkeypatch, caplog):
    engine = vyapaar_agent.engine
    model = Mock()
    model.generate_text.side_effect = [RuntimeError("private details"), "ok"]
    monkeypatch.setattr(engine, "model_inference", model)
    monkeypatch.setattr(engine, "is_connected", True)
    monkeypatch.setattr(engine, "last_call_failed", False)
    assert engine.generate("Apple")["status"] == "LOCAL_SIMULATION_READY"
    assert "private details" not in caplog.text
    assert client.get("/api/health").json()["inference_mode"] == "simulation"
    assert engine.generate("Apple")["status"] == "LIVE_INFERENCE"
    assert client.get("/api/health").json()["inference_mode"] == "cloud"


def test_missing_file_is_not_reseeded(isolated_store):
    isolated_store.unlink()
    with pytest.raises(StorageError):
        vendor_store.create({"name": "test"})
    assert not isolated_store.exists()


def test_cloud_failure_with_simulation_disabled(monkeypatch):
    engine = vyapaar_agent.engine
    model = Mock()
    model.generate_text.side_effect = RuntimeError("private details")
    monkeypatch.setattr(engine, "model_inference", model)
    monkeypatch.setattr(engine, "is_connected", True)
    monkeypatch.setattr(engine, "last_call_failed", False)
    monkeypatch.setattr(settings, "ENABLE_OFFLINE_SIMULATION", False)
    response = client.post("/api/analyze", json={"query": "Pricing for apples"})
    assert response.status_code == 503
    assert "private details" not in response.text
    assert client.get("/api/health").status_code == 503
