from datetime import date

from app.database.session import SessionLocal
from app.models.driver import Driver
from app.models.route_assignment import RouteAssignment
from app.models.vehicle import Vehicle


def test_vehicle_delete_applies_foreign_reference_rules():
    db = SessionLocal()
    try:
        vehicle = Vehicle(registration_number="DELETE-TEST-01", capacity_kg=500)
        db.add(vehicle)
        driver = db.query(Driver).first()
        original_vehicle_id = driver.vehicle_id
        driver.vehicle_id = vehicle.id
        route = RouteAssignment(
            vehicle_id=vehicle.id,
            driver_id=driver.id,
            assigned_date=date.today(),
            route_sequence=[],
        )
        db.add(route)

        db.delete(vehicle)

        refreshed_driver = db.get(Driver, driver.id)
        assert refreshed_driver.vehicle_id is None
        assert db.get(RouteAssignment, route.id) is None
        refreshed_driver.vehicle_id = original_vehicle_id
    finally:
        db.close()


def test_select_query_accepts_pymongo_database_without_truth_testing(monkeypatch):
    from pymongo import MongoClient

    from app.database import session

    client = MongoClient(connect=False)
    try:
        mongo_database = client.get_database("truthiness-test")

        class FakeQuery:
            def __init__(self, model, db):
                assert db is mongo_database

            def filter(self, *expressions):
                return self

            def all(self):
                return []

        monkeypatch.setattr(session, "MongoQuery", FakeQuery)
        field = session.MongoField("id")
        field.model = object

        assert session.SelectQuery(field).values(mongo_database) == []
    finally:
        client.close()


def test_mongo_session_accepts_pymongo_database_without_truth_testing():
    from pymongo import MongoClient

    from app.database.session import MongoSession

    client = MongoClient(connect=False)
    try:
        mongo_database = client.get_database("truthiness-test")

        assert MongoSession(mongo_database).db is mongo_database
    finally:
        client.close()
