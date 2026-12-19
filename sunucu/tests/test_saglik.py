from fastapi.testclient import TestClient

from app.main import app

istemci = TestClient(app)


def test_saglik():
    yanit = istemci.get("/saglik")
    assert yanit.status_code == 200
    assert yanit.json() == {"durum": "ok"}
