import pytest
from sqlalchemy import Column, Integer, String, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Import BaseRepository from your project
from app.core.base_repository import BaseRepository

# Create our own Base for testing
Base = declarative_base()


class DummyModel(Base):
    __tablename__ = "dummy"
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50), nullable=False)


# Configure a SQLite in-memory database for testing
TEST_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(TEST_DATABASE_URL, echo=False)
SessionLocalTest = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="module")
def db_session():
    # Create all tables
    Base.metadata.create_all(bind=engine)
    session = SessionLocalTest()
    try:
        yield session
    finally:
        session.close()
        # Drop all tables after tests are done
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def dummy_repo(db_session):
    # Instantiate a BaseRepository for the DummyModel
    return BaseRepository(DummyModel, db_session)


def test_create_and_get(dummy_repo):
    # Create an instance and save it to the database
    dummy = DummyModel(name="Test")
    created_dummy = dummy_repo.create(dummy)

    # Verify the instance got an id and the correct name
    assert created_dummy.id is not None
    assert created_dummy.name == "Test"

    # Fetch the instance using get() and verify
    fetched = dummy_repo.get(created_dummy.id)
    assert fetched.id == created_dummy.id
    assert fetched.name == "Test"


def test_get_all(dummy_repo):
    # Get all items from the repository
    all_items = dummy_repo.get_all()
    assert len(all_items) >= 1


def test_update(dummy_repo):
    # Create an instance
    dummy = DummyModel(name="Old")
    dummy_repo.create(dummy)
    # Update the name and verify that the update is persisted
    dummy.name = "Updated"
    updated_dummy = dummy_repo.update(dummy)
    assert updated_dummy.name == "Updated"


def test_delete(dummy_repo):
    # Create an instance, then delete it and check that a ValueError is raised when fetching it
    dummy = DummyModel(name="ToDelete")
    created_dummy = dummy_repo.create(dummy)
    dummy_repo.delete(created_dummy.id)

    with pytest.raises(ValueError):
        dummy_repo.get(created_dummy.id)
