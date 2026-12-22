import sys
from pathlib import Path

# Used when Vercel is deployed with Root Directory set to `backend`.
BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from main import app  # noqa: E402

handler = app

