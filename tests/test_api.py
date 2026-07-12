from fastapi.testclient import TestClient
import sys
import os

# Ensure src is importable
ROOT = os.path.dirname(os.path.dirname(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from src.app import app


client = TestClient(app)


def test_root_redirect():
    resp = client.get("/")
    assert resp.status_code == 200 or resp.status_code == 307


def test_get_activities():
    resp = client.get("/activities")
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, dict)
    # Expect at least one activity with participants
    assert any("participants" in a for a in data.values())


def test_signup_and_duplicate():
    activity = list(client.get("/activities").json().keys())[0]
    email = "testuser@example.com"

    # Ensure remove in case previous runs left it
    client.delete(f"/activities/{activity}/participants", params={"email": email})

    # First signup should succeed
    r1 = client.post(f"/activities/{activity}/signup", params={"email": email})
    assert r1.status_code == 200

    # Duplicate signup should be rejected
    r2 = client.post(f"/activities/{activity}/signup", params={"email": email})
    assert r2.status_code == 400


def test_remove_participant():
    activity = list(client.get("/activities").json().keys())[0]
    email = "toremove@example.com"

    # Ensure participant exists
    client.post(f"/activities/{activity}/signup", params={"email": email})

    # Now remove
    r = client.delete(f"/activities/{activity}/participants", params={"email": email})
    assert r.status_code == 200
    # Verify removed
    participants = client.get("/activities").json()[activity]["participants"]
    assert email not in participants
