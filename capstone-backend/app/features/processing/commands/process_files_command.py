import logging
import os
import shutil
import uuid
from datetime import datetime
from tempfile import mkdtemp
from fastapi import UploadFile
from mediatr import Mediator

from app.features.processing.repository import ProcessingRepository

logger = logging.getLogger(__name__)


class ProcessFilesCommand:
    def __init__(self, file: UploadFile):
        self.file = file


@Mediator.handler
class ProcessFilesCommandHandler:
    def __init__(self):
        self.repository = ProcessingRepository()

    async def handle(self, command: ProcessFilesCommand):
        temp_dir = mkdtemp(prefix="uploaded_")
        temp_path = os.path.join(temp_dir, command.file.filename)

        try:
            with open(temp_path, "wb") as dst:
                shutil.copyfileobj(command.file.file, dst)

            details = self.repository.process_and_store(temp_dir)

            return {
                "status": "success",
                "message": "Files processed and embeddings stored in ChromaDB.",
                "timestamp": datetime.utcnow().isoformat(),
                "details": details,
            }

        except Exception as exc:
            logger.exception("Error processing files")
            raise ValueError(str(exc))
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)
