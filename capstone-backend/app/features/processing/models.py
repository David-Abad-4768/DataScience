from pydantic import BaseModel, Field


class ProcessingRequest(BaseModel):
    source_directory: str = Field(..., min_length=1)
