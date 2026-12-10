from pathlib import Path

from app.ingestion.metadata import DocumentManifestEntry, load_manifest


def discover_manifest_entries(documents_root: Path) -> list[DocumentManifestEntry]:
    return load_manifest(documents_root)