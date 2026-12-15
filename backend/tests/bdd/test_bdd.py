"""BDD scenarios mirroring tests/bdd/code_assistant.feature (Gherkin-driven)."""
import pytest
from pytest_bdd import given, parsers, scenario, then, when


@pytest.fixture()
def api(client):
    """Shared step state (client + captured responses)."""
    return {"client": client}


@scenario("code_assistant.feature", "Analyze a snippet and see it in history")
def test_analyze_scenario():
    pass


@scenario("code_assistant.feature", "Oversized code is rejected")
def test_oversized_scenario():
    pass


@scenario("code_assistant.feature", "Health check reports healthy")
def test_health_scenario():
    pass


@given("the API is running with a fake LLM")
def given_api(api):
    assert api["client"].get("/health").status_code == 200


@when("I POST an analysis request with code and a question")
def post_analyze(api):
    api["resp"] = api["client"].post("/api/code/analyze", json={
        "code": "def f(s):\n    return s[::-1]", "question": "What does this do?", "language": "python"})


@when("I POST code larger than 20000 characters")
def post_big(api):
    api["big"] = api["client"].post("/api/code/analyze", json={"code": "x" * 20001, "question": "q?"})


@when(parsers.parse("I GET /health"))
def get_health(api):
    api["health"] = api["client"].get("/health")


@then("I receive an answer and a session id")
def check_answer(api):
    body = api["resp"].json()
    assert api["resp"].status_code == 200 and body["answer"] and body["session_id"]
    api["session_id"] = body["session_id"]


@then("the exchange appears in history for that session")
def check_history(api):
    h = api["client"].get("/api/history", params={"session_id": api["session_id"]}).json()
    assert h["total"] == 1


@then("the API responds 422")
def check_422(api):
    assert api["big"].status_code == 422


@then(parsers.parse('the status is "{status}"'))
def check_status(api, status):
    assert api["health"].json()["status"] == status
