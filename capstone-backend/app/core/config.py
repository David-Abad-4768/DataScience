from dotenv import load_dotenv
from pydantic import Field, ValidationError
from pydantic_settings import BaseSettings
from app.crosscutting.logger import get_logger

load_dotenv()

logger = get_logger(__name__)


class Settings(BaseSettings):
    database_url: str = Field(..., json_schema_extra={"env": "DATABASE_URL"})
    secret_key: str = Field(..., json_schema_extra={"env": "SECRET_KEY"})
    algorithm: str = Field(..., json_schema_extra={"env": "ALGORITHM"})
    access_token_expire_minutes: int = Field(
        ..., json_schema_extra={"env": "ACCESS_TOKEN_EXPIRE_MINUTES"}
    )

    class Config:
        env_file = ".env"
        extra = "ignore"


try:
    settings = Settings()
except ValidationError as e:
    logger.error("Error loading settings: %s", e.json())
    raise
