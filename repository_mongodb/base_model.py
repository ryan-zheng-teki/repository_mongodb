from typing import Optional
from bson import ObjectId

from repository_mongodb.mongo_client import MongoDatabase

class BaseModel:
    __collection_name__: str
    _id: Optional[ObjectId]

    def __init__(self, **kwargs):
        for key, value in kwargs.items():
            setattr(self, key, value)

    @classmethod
    def get_collection(cls, mongo_database: MongoDatabase):
        return mongo_database.get_collection(cls.__collection_name__)