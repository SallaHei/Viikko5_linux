from app import app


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

def test_chat_endpoint():
    client = app.test_client()
    response = client.post(
        "/chat",
        json={"message": "Hei"}
    )

    assert response.status_code == 200
    assert response.json["reply"] == "Sain viestisi: Hei"
