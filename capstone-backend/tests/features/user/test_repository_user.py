import uuid
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.domain.user import UserEntity
from app.core.base import Base
from app.features.user.repository import UserRepository


# Setup in-memory database for testing
engine = create_engine("sqlite:///:memory:")
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)


def test_get_by_username():
    db = TestingSessionLocal()

    # Create test user
    user = UserEntity(
        user_id=str(uuid.uuid4()),
        username="testuser",
        email="test@example.com",
        password="securepassword123",
    )
    db.add(user)
    db.commit()

    # Use repository
    repo = UserRepository(db)
    retrieved = repo.get_by_username("testuser")

    assert retrieved is not None
    assert retrieved.username == "testuser"
    assert retrieved.email == "test@example.com"

    db.close()


def test_get_by_username_not_found():
    db = TestingSessionLocal()
    repo = UserRepository(db)

    result = repo.get_by_username("nonexistent")
    assert result is None
    db.close()


def test_user_repository_instance_singleton():
    # Ensure singleton returns same instance
    instance1 = UserRepository.instance()
    instance2 = UserRepository.instance()
    assert instance1 is instance2
