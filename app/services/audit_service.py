import json
import re
from datetime import datetime, timezone
from pathlib import Path

import structlog

from app.config.settings import get_settings
from app.models.schemas import AuditOutcome, Team

logger = structlog.get_logger(__name__)

_INJECTION_RE = re.compile(r"[\r\n\t]")


def _sanitize(value: str, max_len: int = 500) -> str:
    cleaned = _INJECTION_RE.sub(" ", value or "")
    return cleaned[:max_len]


class AuditService:
    def __init__(self, log_path: Path | None = None):
        settings = get_settings()
        self.log_path = log_path or settings.audit_log_path
        self.log_path.parent.mkdir(parents=True, exist_ok=True)

    def log_event(
        self,
        *,
        team: Team,
        tool: str,
        query: str,
        outcome: AuditOutcome,
    ) -> None:
        record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "team": team.value,
            "tool": _sanitize(tool, 80),
            "query": _sanitize(query),
            "outcome": outcome.value,
        }
        line = json.dumps(record, ensure_ascii=False)
        with self.log_path.open("a", encoding="utf-8") as f:
            f.write(line + "\n")
        logger.info("audit", **record)


def get_audit_service() -> AuditService:
    return AuditService()