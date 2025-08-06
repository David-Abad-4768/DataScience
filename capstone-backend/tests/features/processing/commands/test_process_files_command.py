import pytest
from unittest.mock import patch, MagicMock
from fastapi import UploadFile
from app.features.processing.commands.process_files_command import (
    ProcessFilesCommand,
    ProcessFilesCommandHandler,
)

pytestmark = pytest.mark.asyncio


async def test_process_files_success(tmp_path):
    f = tmp_path / "a.txt"
    f.write_text("hi")
    upload = UploadFile(filename="a.txt", file=open(f, "rb"))
    result = {"dummy": True}
    with patch(
        "app.features.processing.commands.process_files_command.ProcessingRepository"
    ) as Mock:
        Mock.return_value.process_and_store.return_value = result
        handler = ProcessFilesCommandHandler()
        cmd = ProcessFilesCommand(file=upload)
        resp = await handler.handle(cmd)
        assert resp["status"] == "success"
        assert resp["details"] == result


async def test_process_files_failure(tmp_path):
    f = tmp_path / "b.txt"
    f.write_text("x")
    upload = UploadFile(filename="b.txt", file=open(f, "rb"))
    with patch(
        "app.features.processing.commands.process_files_command.ProcessingRepository"
    ) as Mock:
        Mock.return_value.process_and_store.side_effect = Exception("fail")
        handler = ProcessFilesCommandHandler()
        cmd = ProcessFilesCommand(file=upload)
        with pytest.raises(ValueError, match="fail"):
            await handler.handle(cmd)
