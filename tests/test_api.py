from fastapi.testclient import TestClient

from app.main import create_app


def test_ask_hr_question():
    client = TestClient(create_app())
    resp = client.post(
        "/ask",
        headers={"X-API-Key": "test-hr-key"},
        json={"question": "What is the annual leave entitlement?"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "answered"
    assert "24" in body["answer"]
    assert body["citations"]


def test_ask_unknown_returns_refusal():
    client = TestClient(create_app())
    resp = client.post(
        "/ask",
        headers={"X-API-Key": "test-hr-key"},
        json={"question": "What is the quantum entanglement policy?"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "not_found"