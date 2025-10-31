import pytest

from decimal import Decimal
import logging

from repository_mongodb.base_repository import BaseRepository
from repository_mongodb.base_model import BaseModel
from repository_mongodb.mongo_client import MongoDatabase

logger = logging.getLogger(__name__)

class SampleModel2(BaseModel):
    __collection_name__ = "test_collection_2"
    name: str
    age: int
    email: str
    value: Decimal

class Sample2Repository(BaseRepository[SampleModel2]):
    pass

@pytest.fixture(autouse=True, scope="function")
def cleanup_collection(mongo_database):
    yield 
    mongo_database[SampleModel2.__collection_name__].drop()

@pytest.fixture(scope="session")
def repository(mongo_client):
    return Sample2Repository(MongoDatabase(mongo_client))



def test_create(repository):
    obj = SampleModel2(name="John Doe", age=25, email="john@example.com", value=Decimal("2.3"))
    created_obj = repository.create(obj)
    assert created_obj._id is not None
    assert created_obj.name == "John Doe"
    assert created_obj.age == 25
    assert created_obj.email == "john@example.com"
    assert created_obj.value == Decimal('2.3')
    

def test_find_by_id(repository):
    obj = SampleModel2(name="Jane Smith", age=30, email="jane@example.com", value=Decimal("2.3"))
    created_obj = repository.create(obj)
    found_obj = repository.find_by_id(created_obj._id)
    assert found_obj._id == created_obj._id
    assert found_obj.name == "Jane Smith"
    assert found_obj.age == 30
    assert found_obj.email == "jane@example.com"
    assert found_obj.value == Decimal('2.3')

def test_find_all(repository):
    obj1 = SampleModel2(name="Alice", age=35, email="alice@example.com", value=Decimal("11.19"))
    obj2 = SampleModel2(name="Bob", age=40, email="bob@example.com", value=Decimal("2.3"))
    repository.create(obj1)
    repository.create(obj2)
    all_objs = repository.find_all()
    assert len(all_objs) == 2
    assert {obj.name for obj in all_objs} == {"Alice", "Bob"}
    assert {obj.age for obj in all_objs} == {35, 40}
    assert {obj.email for obj in all_objs} == {"alice@example.com", "bob@example.com"}
    assert {obj.value for obj in all_objs} == {Decimal("11.19"), Decimal("2.3")}
