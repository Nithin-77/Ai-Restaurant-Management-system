from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from the backend directory regardless of the current working directory
BACKEND_DIR = Path(__file__).resolve().parent
load_dotenv(BACKEND_DIR / ".env")

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    db_user = os.getenv("DB_USER")
    db_password = os.getenv("DB_PASSWORD")
    db_host = os.getenv("DB_HOST", "localhost")
    db_name = os.getenv("DB_NAME")

    missing = [
        k
        for k, v in {
            "DB_USER": db_user,
            "DB_PASSWORD": db_password,
            "DB_NAME": db_name,
        }.items()
        if not v
    ]

    if missing:
        raise RuntimeError(
            f"MySQL configuration is incomplete. "
            f"Missing environment variables: {', '.join(missing)}. "
            f"Set them in backend/.env and restart."
        )

    DATABASE_URL = (
        f"mysql+pymysql://{db_user}:{db_password}@{db_host}/{db_name}"
    )

# Optional SSL configuration for remote MySQL connections (cloud
# providers such as Aiven, AWS RDS, Azure Database for MySQL often
# require TLS). Controlled entirely by environment variables so local
# development is unaffected when they are not set.
#
# DB_SSL_MODE: disabled | preferred | required | verify-ca | verify-full
# DB_SSL_CA:   path to a CA certificate PEM file (used with verify-ca /
#              verify-full)
_db_ssl_mode = os.getenv("DB_SSL_MODE", "disabled").strip().lower()
_db_ssl_ca = os.getenv("DB_SSL_CA", "").strip()

connect_args = {}

if _db_ssl_mode != "disabled":
    ssl_context = {}
    if _db_ssl_mode in ("verify-ca", "verify-full") and _db_ssl_ca:
        ssl_context["ca"] = _db_ssl_ca
    if _db_ssl_mode == "verify-full":
        ssl_context["check_hostname"] = True
    connect_args["ssl"] = ssl_context if ssl_context else {"ssl_disabled": False}

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=300,
    connect_args=connect_args,
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()