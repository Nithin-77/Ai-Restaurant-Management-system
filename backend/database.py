from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from the backend directory regardless of the current working directory
BACKEND_DIR = Path(__file__).resolve().parent
load_dotenv(BACKEND_DIR / ".env")

DATABASE_URL = os.getenv("DATABASE_URL", "").strip()

if not DATABASE_URL:
    # Fallback for local MySQL development when DATABASE_URL is not set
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
            "Database configuration is incomplete. Set DATABASE_URL "
            "(Supabase PostgreSQL URI) in backend/.env or your deployment "
            f"environment, or set legacy MySQL vars ({', '.join(missing)})."
        )

    DATABASE_URL = (
        f"mysql+pymysql://{db_user}:{db_password}@{db_host}/{db_name}"
    )

# Normalize Postgres URLs (Supabase provides postgresql://...; older hosts use postgres://...)
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = "postgresql+psycopg2://" + DATABASE_URL[len("postgres://"):]
elif DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = "postgresql+psycopg2://" + DATABASE_URL[len("postgresql://"):]

_is_postgres = DATABASE_URL.startswith("postgresql")
_is_mysql = DATABASE_URL.startswith("mysql")

_db_ssl_mode = os.getenv("DB_SSL_MODE", "").strip().lower()
_db_ssl_ca = os.getenv("DB_SSL_CA", "").strip()

connect_args = {}

if _is_postgres:
    # Supabase requires TLS. Honor DB_SSL_MODE if explicitly set, and only
    # default to "require" when connecting to a non-local host without sslmode
    # already embedded in DATABASE_URL.
    if _db_ssl_mode:
        connect_args["sslmode"] = _db_ssl_mode
        if _db_ssl_ca:
            connect_args["sslrootcert"] = _db_ssl_ca
    elif "sslmode=" not in DATABASE_URL and "localhost" not in DATABASE_URL and "127.0.0.1" not in DATABASE_URL:
        connect_args["sslmode"] = "require"
elif _is_mysql and _db_ssl_mode and _db_ssl_mode != "disabled":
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
