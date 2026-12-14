from services.openrouter import detect_language


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200 and r.json()["status"] == "healthy"
    assert r.headers["x-content-type-options"] == "nosniff"

def test_detect_language_heuristic():
    assert detect_language("def foo():\n    print('hi')\n    return 1") == "python"
    assert detect_language("const x = () => { console.log('hi') }") == "javascript"
    assert detect_language("package main\nimport \"fmt\"\nfunc main() { fmt.Print(1) }") == "go"
    assert detect_language("fn main() { let x: Option<i32> = None; println!(\"{:?}\", x); }") == "rust"
    assert detect_language("hello world plain text") == "unknown"

def test_detect_endpoint(client):
    r = client.post("/api/code/detect-language", json={"code": "def f():\n    print(1)"})
    assert r.status_code == 200 and r.json()["language"] in ("python", "unknown")  # AI mock returns python

def test_analyze_flow_and_history(client):
    r = client.post("/api/code/analyze", json={
        "code": "def f(s):\n    return s[::-1]", "question": "What does this do?", "language": "auto"})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["answer"] and body["session_id"]
    h = client.get("/api/history", params={"session_id": body["session_id"]}).json()
    assert h["total"] == 1 and h["items"][0]["question"] == "What does this do?"
    d = client.delete(f"/api/history/{h['items'][0]['id']}")
    assert d.status_code == 200
    assert client.get("/api/history", params={"session_id": body["session_id"]}).json()["total"] == 0

def test_oversized_code_rejected(client):
    r = client.post("/api/code/analyze", json={"code": "x" * 20001, "question": "q?"})
    assert r.status_code == 422

def test_error_responses_do_not_leak(client):
    r = client.post("/api/code/analyze", json={"code": "", "question": ""})
    assert r.status_code == 422
    assert "Traceback" not in r.text

def test_delete_guard_with_token(client, monkeypatch):
    monkeypatch.setenv("HISTORY_ADMIN_TOKEN", "adm-secret")
    h = client.get("/api/history").json()
    if h["items"]:
        iid = h["items"][0]["id"]
        assert client.delete(f"/api/history/{iid}").status_code == 401
        assert client.delete(f"/api/history/{iid}", headers={"X-Admin-Token": "adm-secret"}).status_code == 200
