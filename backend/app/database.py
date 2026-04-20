import os
import logging
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, declarative_base

logger = logging.getLogger(__name__)

DATABASE_DIR = os.environ.get("DATABASE_DIR", "/data")

# Honor DATABASE_URL (e.g. postgresql+psycopg2://user:pass@host:5432/db).
# Fall back to local SQLite for dev / single-node.
DATABASE_URL = os.environ.get("DATABASE_URL", f"sqlite:///{DATABASE_DIR}/cyberrange.db")

IS_SQLITE = DATABASE_URL.startswith("sqlite")

if IS_SQLITE:
    # Ensure the data directory exists only for the local SQLite path.
    try:
        os.makedirs(DATABASE_DIR, exist_ok=True)
    except OSError:
        # /data may not be writable in some environments; log and continue.
        logger.warning("Could not create DATABASE_DIR=%s", DATABASE_DIR)

engine_kwargs = {
    "pool_pre_ping": True,
}

if IS_SQLITE:
    engine_kwargs["connect_args"] = {"check_same_thread": False}
else:
    engine_kwargs["pool_size"] = 10
    engine_kwargs["max_overflow"] = 20

engine = create_engine(DATABASE_URL, **engine_kwargs)


if IS_SQLITE:

    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_connection, connection_record):
        """Enable WAL mode and other performance/safety pragmas for SQLite."""
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.execute("PRAGMA synchronous=NORMAL")
        cursor.execute("PRAGMA busy_timeout=5000")
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()
        logger.debug("SQLite pragmas set: WAL mode, foreign keys ON")


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
