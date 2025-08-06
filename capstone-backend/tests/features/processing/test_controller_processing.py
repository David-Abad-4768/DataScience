import pytest
from fastapi import FastAPI, status
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock
from app.features.processing.controller import ProcessingController
from starlette.datastructures import UploadFile as StarletteUploadFile
import io


@pytest.fixture
def mock_med():
    return AsyncMock()


@pytest.fixture
def app(mock_med):
    a = FastAPI()
    a.include_router(ProcessingController(mock_med).router, prefix="/processing")
    return a


@pytest.fixture
def client(app):
    return TestClient(app)


def test_start_processing_success(client, mock_med):
    mock_med.send_async.return_value = {"ok": True}
    data = {"file": ("test.txt", io.BytesIO(b"hi"), "text/plain")}
    resp = client.post("/processing/process", files=data)
    assert resp.status_code == status.HTTP_200_OK
    assert resp.json() == {"ok": True}


def test_start_processing_failure(client, mock_med):
    mock_med.send_async.side_effect = ValueError("Bad")
    data = {"file": ("test.txt", io.BytesIO(b"x"), "text/plain")}
    resp = client.post("/processing/process", files=data)
    assert resp.status_code == status.HTTP_400_BAD_REQUEST
    assert resp.json()["detail"] == "Bad"
