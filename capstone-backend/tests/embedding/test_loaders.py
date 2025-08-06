import os
import tempfile
import pytest
from PyPDF2 import PdfWriter

from app.embedding.loaders import (
    load_pdf,
    load_txt,
    load_csv,
    load_file,
    process_files,
)


@pytest.fixture
def sample_txt():
    with tempfile.NamedTemporaryFile(mode="w+", delete=False, suffix=".txt") as f:
        f.write("Hello from test")
        return f.name


@pytest.fixture
def sample_csv():
    with tempfile.NamedTemporaryFile(mode="w+", delete=False, suffix=".csv") as f:
        f.write("col1,col2\nval1,val2\nval3,val4")
        return f.name


@pytest.fixture
def sample_pdf():
    pdf_path = tempfile.mktemp(suffix=".pdf")
    writer = PdfWriter()
    writer.add_blank_page(width=72, height=72)
    with open(pdf_path, "wb") as f:
        writer.write(f)
    return pdf_path


def test_load_txt(sample_txt):
    result = load_txt(sample_txt)
    assert result == "Hello from test"


def test_load_csv(sample_csv):
    result = load_csv(sample_csv)
    assert len(result) == 2
    assert all("text" in doc and "metadata" in doc for doc in result)


def test_load_pdf(sample_pdf):
    result = load_pdf(sample_pdf)
    assert isinstance(result, str)


def test_load_file_txt(sample_txt):
    result = load_file(sample_txt)
    assert isinstance(result, list)
    assert result[0]["text"] == "Hello from test"


def test_load_file_csv(sample_csv):
    result = load_file(sample_csv)
    assert len(result) == 2
    assert "text" in result[0]


def test_process_files(sample_txt, sample_csv):
    results = process_files([sample_txt, sample_csv])
    assert isinstance(results, list)
    assert any("Hello from test" in doc["text"] for doc in results)
