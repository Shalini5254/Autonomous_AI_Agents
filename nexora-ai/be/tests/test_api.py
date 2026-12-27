from fastapi.testclient import TestClient
from app.main import app
import uuid

c = TestClient(app)
V = "/api/v1"

def signup():
    r = c.post(f"{V}/auth/register", json={"email": f"{uuid.uuid4().hex}@example.com", "password": "long-password-1", "name": "Asha"})
    assert r.status_code == 201, r.text
    t = r.json()
    h = {"Authorization": "Bearer " + t["access_token"]}
    return h, t, c.get(f"{V}/workspaces", headers=h).json()[0]["id"]

AGENT = {"name": "Scout", "agent_type": "research", "system_prompt": "Research.", "model_provider": "anthropic", "model_name": "claude-sonnet-5-6"}

def test_crud_and_isolation():
    h, _, ws = signup()
    other, _, _ = signup()
    r = c.post(f"{V}/agents?workspace_id={ws}", json=AGENT, headers=h)
    assert r.status_code == 201, r.text
    url = f"{V}/agents/{r.json()['id']}"
    assert c.get(url, headers=other).status_code == 404
    assert c.delete(url, headers=other).status_code == 404
    assert c.get(f"{V}/agents?workspace_id={ws}", headers=other).status_code == 404
    assert c.patch(url, json={"status": "active"}, headers=h).json()["status"] == "active"
    assert c.patch(url, json={"temperature": 5}, headers=h).status_code == 422
    assert c.get(f"{V}/dashboard/overview?workspace_id={ws}", headers=h).json()["active_agents"] == 1
    assert len(c.get(f"{V}/dashboard/activity?workspace_id={ws}", headers=h).json()) == 2
    assert c.delete(url, headers=h).status_code == 204

def test_refresh_rotates_and_logout():
    _, t, _ = signup()
    body = {"refresh_token": t["refresh_token"]}
    new = c.post(f"{V}/auth/refresh", json=body)
    assert new.status_code == 200
    assert c.post(f"{V}/auth/refresh", json=body).status_code == 401
    body = {"refresh_token": new.json()["refresh_token"]}
    assert c.post(f"{V}/auth/logout", json=body).status_code == 204
    assert c.post(f"{V}/auth/refresh", json=body).status_code == 401
