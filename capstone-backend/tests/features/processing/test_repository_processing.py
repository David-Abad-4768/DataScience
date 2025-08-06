import pytest
from unittest.mock import patch, MagicMock
from app.features.processing.repository import ProcessingRepository


@pytest.fixture
def mock_files(tmp_path):
    file1 = tmp_path / "file1.txt"
    file1.write_text("Hello world")
    file2 = tmp_path / "file2.csv"
    file2.write_text("col1,col2\nval1,val2")
    return str(tmp_path)


@patch("app.features.processing.repository.store_in_chromadb")
@patch("app.features.processing.repository.compute_embeddings")
@patch("app.features.processing.repository.process_files")
@patch("app.features.processing.repository.load_model")
def test_process_and_store_success(
    mock_load_model,
    mock_process_files,
    mock_compute_embeddings,
    mock_store_in_chromadb,
    mock_files,
):
    mock_model = MagicMock()
    mock_load_model.return_value = mock_model
    mock_process_files.return_value = [
        {"id": "1", "text": "example", "metadata": {"source": "mock"}}
    ]
    mock_compute_embeddings.return_value = [[0.1, 0.2, 0.3]]

    repo = ProcessingRepository()
    result = repo.process_and_store(mock_files)

    assert result["files_processed"] == 2
    assert result["documents_created"] == 1
    mock_store_in_chromadb.assert_called_once()


def test_get_files_from_directory(tmp_path):
    (tmp_path / "file.txt").write_text("text")
    (tmp_path / "data.csv").write_text("csv")
    (tmp_path / "ignore.md").write_text("should be ignored")

    repo = ProcessingRepository()
    files = repo._get_files_from_directory(str(tmp_path))

    assert len(files) == 2
    assert any("file.txt" in f for f in files)
    assert any("data.csv" in f for f in files)
