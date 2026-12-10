import json
from pathlib import Path

from pydantic import BaseModel, Field

from app.models.schemas import AccessLevel, Team


class DocumentManifestEntry(BaseModel):
    document_id: str
    document_name: str
    relative_path: str
    team: Team
    access_level: AccessLevel
    version: str = "1.0"
    effective_date: str = "2026-01-01"
    document_type: str = "policy"


def load_manifest(documents_root: Path) -> list[DocumentManifestEntry]:
    manifest_path = documents_root / "manifest.json"
    if not manifest_path.exists():
        return []
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    return [DocumentManifestEntry.model_validate(item) for item in data]