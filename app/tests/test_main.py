from fastapi.testclient import TestClient

from main import app, telemetry_store

client = TestClient(app)


def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["service"] == "pulse-telemetry-api"


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_ingest_and_list_telemetry():
    telemetry_store.clear()
    payload = {"device_id": "sensor-01", "metric_name": "ph_level", "value": 7.2}

    post_res = client.post("/telemetry", json=payload)
    assert post_res.status_code == 201
    assert post_res.json()["device_id"] == "sensor-01"

    get_res = client.get("/telemetry")
    assert get_res.status_code == 200
    assert get_res.json()["count"] == 1


def test_ingest_invalid_telemetry():
    response = client.post("/telemetry", json={"device_id": "", "value": "bad"})
    assert response.status_code == 422