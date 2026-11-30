import base64
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "app"))

KEYS = Path("/tmp/torty-keys")
KEYS.mkdir(parents=True, exist_ok=True)


def write_key(env_name: str, filename: str) -> None:
    value = os.getenv(env_name)
    if not value:
        return
    try:
        value = base64.b64decode(value).decode()
    except Exception:
        pass
    (KEYS / filename).write_text(value)


write_key("JWT_PRIVATE_KEY_B64", "private.pem")
write_key("JWT_PUBLIC_KEY_B64", "public.pem")

from main import app  # noqa: E402
