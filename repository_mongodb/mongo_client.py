import logging
from contextvars import ContextVar
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
from repository_mongodb.mongo_config import MongoConfig
from bson.codec_options import TypeRegistry

# Set up logging
logger = logging.getLogger(__name__)


# Add context variable for session
session_context_var: ContextVar[any] = ContextVar("mongo_session", default=None)

class MongoClientBuilder:
    def __init__ (self, **kwargs):
        self._connection_uri = MongoConfig().get_connection_uri()
        self._type_registry = None
        self._kwargs = kwargs

    def with_connection_uri (self, uri: str):
        self._connection_uri = uri
        return self
    
    def with_type_registry (self, type_registry: TypeRegistry):
        self._type_registry = type_registry
        return self
    
    def build (self):
        try:
            logger.debug("Creating MongoClient")
            _mongo_client = MongoClient(
                self._connection_uri,
                type_registry = self._type_registry,
                serverSelectionTimeoutMS=5001,
            )
            # Test connection
            _mongo_client.admin.command('ping')
            logger.debug(f'Successfully connected to MongoDB {id(_mongo_client)} {_mongo_client}')
            return _mongo_client
        except ConnectionFailure as e:
            logger.error(f"Failed to connect to MongoDB: {str(e)}")
            raise
        except ServerSelectionTimeoutError as e:
            logger.error(f"Server selection timeout: {str(e)}")
            raise

class MongoDatabase:
    def __init__(self, mongo_client: MongoClient = None, db_name: str = None):
        self._mongo_client = mongo_client if mongo_client is not None else MongoClientBuilder().build()
        self._db_name = db_name if db_name is not None else MongoConfig().database

    def get_client(self):
        return self._mongo_client
    
    def get_database(self):
        return self._mongo_client[self._db_name]
    
    def get_collection(self, collection_name):
        return self._mongo_client[self._db_name][collection_name]
    