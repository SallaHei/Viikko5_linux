from app import app

app.config["SECRET_KEY"] = "test-secret-key-for-tests-only"

def test_home_page():
    client = app.test_client()
    response = client.get("/")

    assert response.status_code == 200
    assert b"Viikko 5 - AI Chat" in response.data


def test_health_endpoint():
    client = app.test_client()
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json["status"] == "ok"


def test_chat_endpoint(monkeypatch):
    monkeypatch.setattr(
        "app.get_ai_reply",
        lambda message, session_id: f"Testivastaus: {message}"
    )

    class FakeCursor:
        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            pass

        def execute(self, *args):
            pass

    class FakeConnection:
        def cursor(self):
            return FakeCursor()

        def commit(self):
            pass

        def close(self):
            pass

    monkeypatch.setattr(
        "app.get_db_connection",
        lambda: FakeConnection()
    )

    client = app.test_client()
    response = client.post("/chat", json={"message": "Hei"})

    assert response.status_code == 200
    assert response.json["reply"] == "Testivastaus: Hei"

def test_deployment_blocked_by_failure():
    assert False, "Tämä testi epäonnistuu tarkoituksella"
