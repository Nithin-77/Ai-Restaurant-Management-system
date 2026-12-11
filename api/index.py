import sys
import os
from pathlib import Path

# Path setup: api/index.py runs from the project root on Vercel.
# Add the project root and backend directory to sys.path so that
# `from backend.main import app` resolves correctly.
ROOT_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = ROOT_DIR / "backend"

for p in (str(ROOT_DIR), str(BACKEND_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

# Import the FastAPI ASGI application
from backend.main import app  # noqa: E402

# Vercel's @vercel/python builder looks for a module-level `handler`
# that is an ASGI application. FastAPI instances are ASGI apps.
handler = app