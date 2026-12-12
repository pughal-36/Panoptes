import os
import sys

_BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
if _BACKEND_DIR not in sys.path:
    sys.path.insert(0, _BACKEND_DIR)

from app.db.models import (  # noqa: E402,F401
    ComplianceRule,
    FontHeightThreshold,
    InspectionRecord,
    UserAccount,
)
from app.db.seed import seed_database  # noqa: E402,F401
from app.db.session import Base, SessionLocal, engine, get_db  # noqa: E402,F401
from app.core.config import settings  # noqa: E402

DATABASE_URL = settings.database_url

if DATABASE_URL.startswith("sqlite"):
    Base.metadata.create_all(bind=engine)
    seed_database()
