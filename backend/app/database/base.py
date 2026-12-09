"""Import model classes so relationship resolution and indexes are registered."""
from app.models.audit_log import AuditLog
from app.models.batch import Batch
from app.models.collection import Collection
from app.models.distributor import Distributor
from app.models.driver import Driver
from app.models.email_verification import EmailVerification
from app.models.facility import Facility
from app.models.market import Market
from app.models.notification import Notification
from app.models.processing import ProcessingRecord
from app.models.route_assignment import RouteAssignment
from app.models.status_history import RequestStatusHistory
from app.models.user import User
from app.models.vehicle import Vehicle
from app.models.waste_request import WasteRequest

MODELS = (
    AuditLog,
    Batch,
    Collection,
    Distributor,
    Driver,
    EmailVerification,
    Facility,
    Market,
    Notification,
    ProcessingRecord,
    RouteAssignment,
    RequestStatusHistory,
    User,
    Vehicle,
    WasteRequest,
)
