import os
import pytest
from pydantic import ValidationError
from app.core.config import Settings


def test_settings_success():
    # Set environment variables for testing
    os.environ["DATABASE_URL"] = "sqlite:///test.db"
    os.environ["SECRET_KEY"] = "test-secret"
    os.environ["ALGORITHM"] = "HS256"
    os.environ["ACCESS_TOKEN_EXPIRE_MINUTES"] = "60"

    # Instantiate Settings and verify that values are correctly loaded
    test_settings = Settings()
    assert test_settings.database_url == "sqlite:///test.db"
    assert test_settings.secret_key == "test-secret"
    assert test_settings.algorithm == "HS256"
    assert test_settings.access_token_expire_minutes == 60


def test_settings_missing_env():
    # Remove environment variables to simulate missing configuration
    for var in [
        "DATABASE_URL",
        "SECRET_KEY",
        "ALGORITHM",
        "ACCESS_TOKEN_EXPIRE_MINUTES",
    ]:
        os.environ.pop(var, None)

    # Create a subclass of Settings that disables env file loading
    class TestSettings(Settings):
        class Config:
            env_file = None
            extra = "ignore"

    # Expect a ValidationError because required env variables are missing
    with pytest.raises(ValidationError):
        _ = TestSettings()
