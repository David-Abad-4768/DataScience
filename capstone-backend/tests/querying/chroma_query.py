import pytest
from unittest.mock import MagicMock, patch
from app.querying.chroma_query import query_chromadb


@pytest.fixture
def mock_model():
    model = MagicMock()
    model.encode.return_value = [[0.1, 0.2, 0.3]]
    return model


@patch("app.querying.chroma_query.get_chroma_client")
def test_query_chromadb_success(mock_get_client, mock_model):
    # Setup mock collection and client
    mock_collection = MagicMock()
    mock_collection.query.return_value = {
        "documents": [["Doc1 content", "Doc2 content"]],
        "distances": [[0.1, 0.2]],
        "metadatas": [[{"source": "a"}, {"source": "b"}]],
    }

    mock_client = MagicMock()
    mock_client.get_or_create_collection.return_value = mock_collection
    mock_get_client.return_value = mock_client

    query = "example query"
    result = query_chromadb(query, mock_model)

    assert "Doc1 content" in result
    assert "---" in result
    assert mock_model.encode.called
    assert mock_collection.query.called


@patch("app.querying.chroma_query.get_chroma_client")
def test_query_chromadb_no_docs(mock_get_client, mock_model):
    mock_collection = MagicMock()
    mock_collection.query.return_value = {"documents": [[]]}
    mock_client = MagicMock()
    mock_client.get_or_create_collection.return_value = mock_collection
    mock_get_client.return_value = mock_client

    query = "empty query"
    result = query_chromadb(query, mock_model)
    assert result == ""


def test_query_chromadb_encoding_error():
    broken_model = MagicMock()
    broken_model.encode.side_effect = Exception("encoding fail")

    result = query_chromadb("fail", broken_model)
    assert result == ""


@patch(
    "app.querying.chroma_query.get_chroma_client",
    side_effect=Exception("connection fail"),
)
def test_query_chromadb_connection_error(mock_get_client, mock_model):
    result = query_chromadb("connection test", mock_model)
    assert result == ""
