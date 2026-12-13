from app.api.routes import chat as chat_route


def test_chat_requires_openrouter_configuration(client, monkeypatch):
    monkeypatch.setattr(chat_route.settings, "OPENROUTER_API_KEY", "")

    response = client.post("/api/chat", json={"messages": [{"role": "user", "content": "What is SmartVeg?"}]})

    assert response.status_code == 503
    assert "OPENROUTER_API_KEY" in response.json()["detail"]


def test_chat_sends_project_context_and_returns_provider_reply(client, monkeypatch):
    captured = {}
    monkeypatch.setattr(chat_route.settings, "OPENROUTER_API_KEY", "test-openrouter-key")

    class FakeResponse:
        def raise_for_status(self):
            return None

        def json(self):
            return {"choices": [{"message": {"content": "SmartVeg coordinates vegetable-waste collection."}}]}

    class FakeAsyncClient:
        def __init__(self, timeout):
            captured["timeout"] = timeout

        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc_value, traceback):
            return None

        async def post(self, url, headers, json):
            captured.update(url=url, headers=headers, payload=json)
            return FakeResponse()

    monkeypatch.setattr(chat_route.httpx, "AsyncClient", FakeAsyncClient)

    response = client.post(
        "/api/chat",
        json={"messages": [{"role": "user", "content": "What does SmartVeg do?"}]},
    )

    assert response.status_code == 200
    assert response.json()["reply"] == "SmartVeg coordinates vegetable-waste collection."
    assert captured["headers"]["Authorization"] == "Bearer test-openrouter-key"
    assert captured["payload"]["messages"][0]["role"] == "system"
    assert "vegetable-waste" in captured["payload"]["messages"][0]["content"]


def test_chat_rejects_invalid_conversation(client):
    response = client.post(
        "/api/chat",
        json={"messages": [{"role": "assistant", "content": "Only assistant text"}]},
    )

    assert response.status_code == 422
