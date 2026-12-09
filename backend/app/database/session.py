"""Synchronous MongoDB persistence and the small query API used by the app."""
from __future__ import annotations

import re
from datetime import date, datetime
from enum import Enum
from typing import Any, Generator

from pymongo import MongoClient, ReturnDocument

from app.core.config import settings


def _client_factory():
    if settings.MONGODB_TEST_MODE:
        import mongomock

        return mongomock.MongoClient(settings.MONGODB_URL)
    return MongoClient(settings.MONGODB_URL, serverSelectionTimeoutMS=5000)


client = _client_factory()
database = client.get_default_database(settings.MONGODB_DATABASE)

_DELETE_RULES = {
    "users": (
        ("distributors", "user_id", "delete"),
        ("drivers", "user_id", "delete"),
        ("notifications", "user_id", "delete"),
        ("email_verifications", "user_id", "delete"),
        ("audit_logs", "actor_user_id", "null"),
        ("request_status_history", "changed_by_user_id", "null"),
    ),
    "distributors": (("waste_requests", "distributor_id", "delete"),),
    "drivers": (
        ("collections", "driver_id", "null"),
        ("route_assignments", "driver_id", "null"),
    ),
    "markets": (("distributors", "market_id", "null"),),
    "vehicles": (
        ("drivers", "vehicle_id", "null"),
        ("batches", "vehicle_id", "null"),
        ("collections", "vehicle_id", "null"),
        ("route_assignments", "vehicle_id", "delete"),
    ),
    "facilities": (
        ("batches", "facility_id", "null"),
        ("processing_records", "facility_id", "delete"),
    ),
    "waste_requests": (
        ("collections", "request_id", "delete"),
        ("request_status_history", "request_id", "delete"),
    ),
    "batches": (
        ("collections", "batch_id", "null"),
        ("processing_records", "batch_id", "delete"),
    ),
}


class MongoExpression:
    def __init__(self, query: dict[str, Any]):
        self.query = query


class MongoField:
    __hash__ = object.__hash__

    def __init__(self, name: str):
        self.name = name
        self.model = None

    def __get__(self, instance, owner):
        return self if instance is None else instance.__dict__.get(self.name)

    def __set__(self, instance, value):
        instance.__dict__[self.name] = value

    def __eq__(self, value):
        return MongoExpression({self.name: _mongo_value(value)})

    def __ne__(self, value):
        return MongoExpression({self.name: {"$ne": _mongo_value(value)}})

    def is_(self, value):
        return self == value

    def in_(self, values):
        if isinstance(values, SelectQuery):
            return MongoExpression({self.name: {"$in": values}})
        return MongoExpression({self.name: {"$in": [_mongo_value(value) for value in values]}})

    def ilike(self, pattern: str):
        escaped = re.escape(pattern).replace("%", ".*").replace("_", ".")
        return MongoExpression({self.name: {"$regex": f"^{escaped}$", "$options": "i"}})

    def desc(self):
        return (self.name, -1)

    def asc(self):
        return (self.name, 1)


def _mongo_value(value):
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, date) and not isinstance(value, datetime):
        return datetime.combine(value, datetime.min.time())
    return value


def and_(*expressions):
    return MongoExpression({"$and": [expression.query for expression in expressions]})


def or_(*expressions):
    return MongoExpression({"$or": [expression.query for expression in expressions]})


def _resolve_queries(value, db):
    if isinstance(value, SelectQuery):
        return value.values(db)
    if isinstance(value, dict):
        return {key: _resolve_queries(item, db) for key, item in value.items()}
    if isinstance(value, list):
        return [_resolve_queries(item, db) for item in value]
    return value


class SelectQuery:
    def __init__(self, field):
        self.field = field
        self.model = field.model
        self.filters = []

    def where(self, *expressions):
        self.filters.extend(expressions)
        return self

    def values(self, db=None):
        query = self.model and MongoQuery(self.model, db or database)
        if query is None:
            return []
        query.filter(*self.filters)
        return [getattr(row, self.field.name) for row in query.all()]


def select(field):
    return SelectQuery(field)


class MongoQuery:
    def __init__(self, model, db):
        self.model = model
        self.db = db
        self.filters: list[dict] = []
        self.sorting: list[tuple[str, int]] = []
        self.skip_count = 0
        self.limit_count = 0

    @property
    def collection(self):
        return self.db[self.model.__collection__]

    def filter(self, *expressions):
        for expression in expressions:
            self.filters.append(_resolve_queries(expression.query, self.db))
        return self

    def order_by(self, *fields):
        for field in fields:
            if isinstance(field, tuple):
                self.sorting.append(field)
            else:
                self.sorting.append((field.name, 1))
        return self

    def offset(self, amount: int):
        self.skip_count = amount
        return self

    def limit(self, amount: int):
        self.limit_count = amount
        return self

    def _mongo_filter(self):
        if not self.filters:
            return {}
        if len(self.filters) == 1:
            return self.filters[0]
        return {"$and": self.filters}

    def all(self):
        cursor = self.collection.find(self._mongo_filter())
        if self.sorting:
            cursor = cursor.sort(self.sorting)
        if self.skip_count:
            cursor = cursor.skip(self.skip_count)
        if self.limit_count:
            cursor = cursor.limit(self.limit_count)
        return [self.model._from_document(document, self.db) for document in cursor]

    def first(self):
        cursor = self.collection.find(self._mongo_filter())
        if self.sorting:
            cursor = cursor.sort(self.sorting)
        if self.skip_count:
            cursor = cursor.skip(self.skip_count)
        document = next(cursor.limit(1), None)
        return self.model._from_document(document, self.db) if document else None

    def count(self):
        return self.collection.count_documents(self._mongo_filter())

    def update(self, values, **_kwargs):
        updates = {
            key.name if isinstance(key, MongoField) else key: _mongo_value(value)
            for key, value in values.items()
        }
        return self.collection.update_many(self._mongo_filter(), {"$set": updates}).modified_count


class MongoSession:
    def __init__(self, db=None):
        self.db = db or database

    def query(self, model):
        return MongoQuery(model, self.db)

    def get(self, model, identity):
        document = self.db[model.__collection__].find_one({model.__id_field__: identity})
        return model._from_document(document, self.db) if document else None

    def add(self, instance):
        collection = self.db[instance.__collection__]
        identity = getattr(instance, instance.__id_field__, None)
        if identity is None:
            counters = self.db["_counters"]
            max_document = collection.find_one(
                {}, sort=[(instance.__id_field__, -1)], projection={instance.__id_field__: 1}
            )
            counters.update_one(
                {"_id": instance.__collection__},
                {"$setOnInsert": {"value": max_document.get(instance.__id_field__, 0) if max_document else 0}},
                upsert=True,
            )
            identity = self.db["_counters"].find_one_and_update(
                {"_id": instance.__collection__},
                {"$inc": {"value": 1}},
                upsert=True,
                return_document=ReturnDocument.AFTER,
            )["value"]
            setattr(instance, instance.__id_field__, identity)
        document = instance._to_document()
        collection.replace_one({instance.__id_field__: identity}, document, upsert=True)
        instance._attach(self.db)
        return instance

    def add_all(self, instances):
        for instance in instances:
            self.add(instance)

    def flush(self):
        return None

    def commit(self):
        return None

    def refresh(self, instance):
        document = self.db[instance.__collection__].find_one(
            {instance.__id_field__: getattr(instance, instance.__id_field__)}
        )
        if document:
            refreshed = instance.__class__._from_document(document, self.db)
            instance.__dict__.update(refreshed.__dict__)

    def delete(self, instance):
        self._delete_document(
            instance.__collection__,
            instance.__id_field__,
            getattr(instance, instance.__id_field__),
        )

    def _delete_document(self, collection_name, id_field, identity):
        for related_collection, foreign_field, action in _DELETE_RULES.get(collection_name, ()):
            collection = self.db[related_collection]
            query = {foreign_field: identity}
            if action == "null":
                collection.update_many(query, {"$set": {foreign_field: None}})
            else:
                for document in collection.find(query):
                    related_id_field = "user_id" if related_collection == "email_verifications" else "id"
                    self._delete_document(
                        related_collection,
                        related_id_field,
                        document[related_id_field],
                    )
        self.db[collection_name].delete_one({id_field: identity})

    def close(self):
        return None


Session = MongoSession
SessionLocal = MongoSession


def ensure_indexes():
    indexes = {
        "users": [("email", True), ("role", False)],
        "distributors": [("user_id", True)],
        "drivers": [("user_id", True)],
        "waste_requests": [("request_number", True), ("distributor_id", False), ("status", False)],
        "batches": [("batch_number", True), ("status", False)],
        "collections": [("request_id", False), ("batch_id", False), ("driver_id", False)],
        "email_verifications": [("expires_at", False)],
        "notifications": [("user_id", False)],
        "processing_records": [("batch_id", False), ("facility_id", False)],
        "route_assignments": [("vehicle_id", False), ("assigned_date", False)],
    }
    for collection_name, fields in indexes.items():
        for field, unique in fields:
            database[collection_name].create_index(field, unique=unique)
    database["email_verifications"].create_index("user_id", unique=True)
    for collection_name in (
        "audit_logs",
        "batches",
        "collections",
        "distributors",
        "drivers",
        "facilities",
        "markets",
        "notifications",
        "processing_records",
        "route_assignments",
        "request_status_history",
        "users",
        "vehicles",
        "waste_requests",
    ):
        database[collection_name].create_index("id", unique=True)


def get_db() -> Generator[MongoSession, None, None]:
    db = MongoSession()
    try:
        yield db
    finally:
        db.close()


class MongoModel:
    __collection__ = ""
    __fields__: tuple[str, ...] = ()
    __defaults__: dict[str, Any] = {}
    __enums__: dict[str, type[Enum]] = {}
    __id_field__ = "id"
    __relations__: dict[str, tuple[str, str, str, bool]] = {}

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        cls.__collection__ = cls.__collection__ or cls.__name__.lower()
        for field in cls.__fields__:
            mongo_field = MongoField(field)
            mongo_field.model = cls
            setattr(cls, field, mongo_field)

    def __init__(self, **values):
        for field in self.__fields__:
            value = values.get(field, self.__defaults__.get(field))
            if callable(value) and not isinstance(value, type):
                value = value()
            if field in getattr(self, "__dates__", ()) and isinstance(value, datetime):
                value = value.date()
            enum_type = self.__enums__.get(field)
            if value is not None and enum_type and not isinstance(value, enum_type):
                value = enum_type(value)
            setattr(self, field, value)
        self._session_db = database

    def _attach(self, db):
        self._session_db = db
        self._persist = True
        return self

    def __setattr__(self, name, value):
        object.__setattr__(self, name, value)
        if name in self.__fields__ and getattr(self, "_persist", False):
            identity = getattr(self, self.__id_field__, None)
            if identity is not None:
                self._session_db[self.__collection__].update_one(
                    {self.__id_field__: identity}, {"$set": {name: _mongo_value(value)}}
                )

    def _to_document(self):
        return {
            field: _mongo_value(getattr(self, field))
            for field in self.__fields__
            if getattr(self, field) is not None or field in self.__defaults__
        }

    @classmethod
    def _from_document(cls, document, db):
        values = {field: document.get(field) for field in cls.__fields__}
        instance = cls(**values)
        instance._attach(db)
        return instance

    def __getattr__(self, name):
        relation = self.__relations__.get(name)
        if relation is None:
            raise AttributeError(name)
        model_name, local_field, remote_field, many = relation
        from app.database import base

        model = next(
            item for item in base.MODELS if item.__name__ == model_name
        )
        result = MongoQuery(model, self._session_db).filter(
            MongoExpression({remote_field: getattr(self, local_field)})
        ).all()
        if many:
            return result
        return result[0] if result else None
