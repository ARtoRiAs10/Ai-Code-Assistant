def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200 and r.json()["status"] == "healthy"
    assert r.headers["x-content-type-options"] == "nosniff"

def test_detect_endpoint(client):
    r = client.post("/api/code/detect-language", json={"code": "def f():\n    print(1)"})
    assert r.status_code == 200 and r.json()["language"] == "python"

def test_analyze_flow_and_history(client):
    r = client.post("/api/code/analyze", json={"code": "def f(s):\n    return s[::-1]", "question": "What does this do?", "language": "auto"})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["answer"] and body["session_id"]
    h = client.get("/api/history", params={"session_id": body["session_id"]}).json()
    assert h["total"] == 1 and h["items"][0]["question"] == "What does this do?"
    assert client.delete(f"/api/history/{h['items'][0]['id']}").status_code == 200
    assert client.get("/api/history", params={"session_id": body["session_id"]}).json()["total"] == 0

def test_conversation_flow(client):
    r = client.post("/api/code/conversation", json={"code": "x=1", "messages": [{"role": "user", "content": "hi"}, {"role": "assistant", "content": "hello"}, {"role": "user", "content": "more?"}], "language": "python"})
    assert r.status_code == 200 and r.json()["answer"]

def test_oversized_code_rejected(client):
    assert client.post("/api/code/analyze", json={"code": "x" * 20001, "question": "q?"}).status_code == 422

def test_empty_payload_rejected_without_leak(client):
    r = client.post("/api/code/analyze", json={"code": "", "question": ""})
    assert r.status_code == 422 and "Traceback" not in r.text

def test_delete_guard_with_token(make_client):
    with make_client(history_admin_token="adm-secret") as c:
        c.post("/api/code/analyze", json={"code": "x=1", "question": "q?", "language": "python"})
        iid = c.get("/api/history").json()["items"][0]["id"]
        assert c.delete(f"/api/history/{iid}").status_code == 401
        assert c.delete(f"/api/history/{iid}", headers={"X-Admin-Token": "adm-secret"}).status_code == 200

def test_history_pagination_bounds(client):
    assert client.get("/api/history", params={"limit": 0}).status_code == 422
    assert client.get("/api/history", params={"limit": 101}).status_code == 422

def test_rate_limit_returns_429(make_client):
    with make_client(rate_limit_per_minute=2) as c:
        payload = {"code": "def f():\n    print(1)"}
        assert c.post("/api/code/detect-language", json=payload).status_code == 200
        assert c.post("/api/code/detect-language", json=payload).status_code == 200
        r = c.post("/api/code/detect-language", json=payload)
        assert r.status_code == 429 and r.headers["retry-after"] == "60"
