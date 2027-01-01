import os
from dataclasses import dataclass
@dataclass(frozen=True)
class Config:
    db_path: str = os.environ.get("OMNIWARDEN_DB","omniwarden.db")
    host: str = os.environ.get("OMNIWARDEN_HOST","127.0.0.1")  # loopback default; do not expose without TLS+auth
    port: int = int(os.environ.get("OMNIWARDEN_PORT","8765"))
    require_auth: bool = os.environ.get("OMNIWARDEN_REQUIRE_AUTH","0")=="1"
    environment: str = os.environ.get("OMNIWARDEN_ENV","development")
