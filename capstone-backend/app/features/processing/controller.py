import logging
from fastapi import APIRouter, UploadFile, File, HTTPException, status
from mediatr import Mediator

from app.features.processing.commands.process_files_command import ProcessFilesCommand
from app.crosscutting.logger import get_logger

logger = get_logger(__name__)


class ProcessingController:
    def __init__(self, mediator: Mediator):
        self.mediator = mediator
        self.router = APIRouter(tags=["Processing"])
        self.router.post("/process")(self.start_processing)

    async def start_processing(self, file: UploadFile = File(...)):
        try:
            return await self.mediator.send_async(ProcessFilesCommand(file))
        except ValueError as exc:
            logging.error("Processing error: %s", exc)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(exc),
            )
