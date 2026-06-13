from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"

def test_latest():
    r = client.get("/latest")
    assert r.status_code == 200
    data = r.json()
    assert "fill_percent" in data
    assert "status" in data

def test_simulate_full():
    r = client.get("/simulate/full")
    assert r.status_code == 200
    data = r.json()
    assert data["source"] == "simulation"
    assert data["fill_percent"] >= 0

def test_dashboard_data():
    r = client.get("/dashboard-data")
    assert r.status_code == 200
    data = r.json()
    assert "latest" in data
    assert "readings" in data
    assert "stats" in data
