import pytest
from unittest.mock import MagicMock
from sentence_transformers import SentenceTransformer
from app.embedding.embeddings import (
    _get_chroma_client,
    store_in_chromadb,
    load_model,
    compute_embeddings,
)


# Test _get_chroma_client with mock
def test_get_chroma_client_success(monkeypatch):
    mock_client = MagicMock()
    mock_client.heartbeat.return_value = True

    monkeypatch.setattr("chromadb.HttpClient", lambda host, port: mock_client)
    client = _get_chroma_client(max_retries=1, delay=0)

    assert client is mock_client
    mock_client.heartbeat.assert_called_once()


# Test load_model loads a valid SentenceTransformer
def test_load_model_success():
    model = load_model("all-MiniLM-L6-V1")
    assert isinstance(model, SentenceTransformer)


# Test compute_embeddings handles empty input
def test_compute_embeddings_empty_list():
    model = load_model("all-MiniLM-L6-V1")
    embeddings = compute_embeddings([], model)
    assert embeddings == []


# Test store_in_chromadb processes batches correctly
def test_store_in_chromadb(monkeypatch):
    mock_collection = MagicMock()
    mock_client = MagicMock()
    mock_client.get_or_create_collection.return_value = mock_collection

    monkeypatch.setattr(
        "app.embedding.embeddings._get_chroma_client", lambda: mock_client
    )

    documents = [
        {"id": "1", "text": "Text 1", "metadata": {"source": "test"}},
        {"id": "2", "text": "Text 2", "metadata": {"source": "test"}},
    ]
    embeddings = [[0.1] * 384, [0.2] * 384]

    store_in_chromadb(documents, embeddings)

    mock_collection.add.assert_called()
    assert mock_collection.add.call_count == 1
