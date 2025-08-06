import sqlalchemy
from app.core.base import Base


def test_declarative_base_initialization():
    # Verify that Base is a type (a class)
    assert isinstance(Base, type)

    # Define a dummy model using Base
    class DummyModel(Base):
        __tablename__ = "dummy_model"
        id = sqlalchemy.Column(sqlalchemy.Integer, primary_key=True)

    # Check if the __tablename__ attribute is correctly set
    assert DummyModel.__tablename__ == "dummy_model"

    # Validate that the model is properly mapped (has a mapper)
    mapper = sqlalchemy.inspect(DummyModel)
    assert mapper is not None
    assert mapper.local_table.name == "dummy_model"
