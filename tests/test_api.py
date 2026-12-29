from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

def test_api_health():
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "ONLINE"
    assert "granite_model" in data

def test_api_mandi_markets():
    res = client.get("/api/mandi/markets")
    assert res.status_code == 200
    markets = res.json()
    assert len(markets) > 0

def test_api_mandi_rates():
    res = client.post("/api/mandi/rates", json={"commodity": "tomato", "location": "Pune"})
    assert res.status_code == 200
    data = res.json()
    assert "wholesale_rates" in data
    assert "pricing_recommendation" in data

def test_api_analyze_vendor():
    payload = {
        "query": "Camp area mein seasonal fruits bechta hoon",
        "commodity": "Apple",
        "location": "Camp Area, Pune",
        "vendor_name": "Ramesh Fruit Corner",
        "language": "hi",
        "upi_id": "ramesh@upi"
    }
    res = client.post("/api/analyze", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["success"] is True
    assert "agent_roadmap" in data
    assert "reasoning_trace" in data

def test_api_generate_qr():
    res = client.post("/api/generate-qr", json={
        "upi_id": "vendor@upi",
        "vendor_name": "Ramesh Hawkers",
        "amount": 99.0
    })
    assert res.status_code == 200
    data = res.json()
    assert "qr_base64" in data

def test_api_translations():
    res = client.get("/api/translations")
    assert res.status_code == 200
    langs = res.json()
    assert "hi" in langs
    assert "mr" in langs
    assert "ta" in langs
    assert "te" in langs

def test_api_vendors_crud():
    # 1. Get all vendors
    res = client.get("/api/vendors")
    assert res.status_code == 200
    vendors = res.json()
    assert len(vendors) > 0
    first_id = vendors[0]["id"]

    # 2. Add product
    prod_res = client.post(f"/api/vendors/{first_id}/products", json={
        "name": "Test Fresh Mango",
        "price": 80.0,
        "unit": "Kg"
    })
    assert prod_res.status_code == 200
    prod_data = prod_res.json()
    assert prod_data["name"] == "Test Fresh Mango"

    # 3. Toggle stock
    toggle_res = client.post(f"/api/vendors/{first_id}/products/{prod_data['id']}/toggle")
    assert toggle_res.status_code == 200

    # 4. Record ledger sale
    ledger_res = client.post(f"/api/vendors/{first_id}/ledger", json={
        "date": "2026-09-13",
        "wholesale_cost": 1000.0,
        "sales_revenue": 1600.0,
        "spoilage_loss": 50.0
    })
    assert ledger_res.status_code == 200
    assert ledger_res.json()["net_profit"] == 550.0



def test_invalid_ledger_amounts_leave_records_unchanged(isolated_store):
    before = isolated_store.read_bytes()
    vendor_id = client.get("/api/vendors").json()[0]["id"]
    for field in ("wholesale_cost", "sales_revenue", "spoilage_loss"):
        for value in (-1, "NaN", "Infinity"):
            body = {"date": "2026-12-28", "wholesale_cost": 10, "sales_revenue": 25}
            body[field] = value
            assert client.post(f"/api/vendors/{vendor_id}/ledger", json=body).status_code == 422
    assert isolated_store.read_bytes() == before


def test_private_operator_mode(monkeypatch):
    import secrets
    password = secrets.token_urlsafe()
    monkeypatch.setenv("VYAPAAR_OPERATOR_PASSWORD", password)
    assert client.get("/api/vendors").status_code == 401
    assert client.get("/").status_code == 401
    response = client.get("/api/vendors", auth=("operator", password))
    assert response.status_code == 200
    assert "no-store" in response.headers["cache-control"]
    assert client.post("/api/analyze", headers={"Origin": "https://example.org"},
                       auth=("operator", password), json={}).status_code == 403
