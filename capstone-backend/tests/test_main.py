from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_redirect_to_swagger():
    response = client.get("/", follow_redirects=False)
    assert response.status_code in (307, 302)
    assert response.headers["location"] == "/docs"


def test_docs_endpoint_exists():
    response = client.get("/docs")
    assert response.status_code == 200


def test_openapi_endpoint_exists():
    response = client.get("/openapi.json")
    assert response.status_code == 200
