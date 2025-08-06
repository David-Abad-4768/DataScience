import pytest
from pydantic import ValidationError
from app.features.processing.models import ProcessingRequest


def test_processing_request_valid():
    request = ProcessingRequest(source_directory="/path/to/files")
    assert request.source_directory == "/path/to/files"


def test_processing_request_missing_directory():
    with pytest.raises(ValidationError):
        ProcessingRequest()


def test_processing_request_empty_string():
    with pytest.raises(ValidationError):
        ProcessingRequest(source_directory="")
