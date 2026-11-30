import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "app"))

KEYS = Path("/tmp/torty-keys")
KEYS.mkdir(parents=True, exist_ok=True)
if os.getenv("JWT_PRIVATE_KEY"):
    (KEYS / "private.pem").write_text(os.environ["JWT_PRIVATE_KEY"])
if os.getenv("JWT_PUBLIC_KEY"):
    (KEYS / "public.pem").write_text(os.environ["JWT_PUBLIC_KEY"])

from main import app  # noqa: E402
