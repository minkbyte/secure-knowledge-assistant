from pathlib import Path

from app.config.settings import get_settings
from app.embeddings.embedding_service import EmbeddingService
from app.ingestion.chunker import chunk_section
from app.ingestion.metadata import DocumentManifestEntry, load_manifest
from app.ingestion.parser import parse_document
from app.models.schemas import ChunkMetadata
from app.retrieval.vector_store import VectorStore


class IngestionPipeline:
    def __init__(
        self,
        vector_store: VectorStore | None = None,
        embedding_service: EmbeddingService | None = None,
    ):
        self.settings = get_settings()
        self.vector_store = vector_store or VectorStore()
        self.embedding_service = embedding_service or EmbeddingService()

    def ingest_manifest(self, documents_root: Path | None = None) -> int:
        root = documents_root or self.settings.documents_root
        entries = load_manifest(root)
        total = 0
        for entry in entries:
            total += self.ingest_entry(entry, root)
        return total

    def ingest_entry(self, entry: DocumentManifestEntry, documents_root: Path) -> int:
        path = documents_root / entry.relative_path
        if not path.exists():
            raise FileNotFoundError(f"Document not found: {path}")
        parsed = parse_document(path)
        chunk_metas: list[ChunkMetadata] = []
        for section in parsed.sections:
            for chunk_id, content in chunk_section(section, entry.document_id):
                chunk_metas.append(
                    ChunkMetadata(
                        document_id=entry.document_id,
                        document_name=entry.document_name,
                        section_id=section.section_id,
                        section_title=section.section_title,
                        team=entry.team.value,
                        access_level=entry.access_level.value,
                        version=entry.version,
                        effective_date=entry.effective_date,
                        document_type=entry.document_type,
                        chunk_id=chunk_id,
                        page_number=section.page_number,
                        content=content,
                    )
                )
        if not chunk_metas:
            return 0
        embeddings = self.embedding_service.embed_texts([c.content for c in chunk_metas])
        self.vector_store.upsert_chunks(chunk_metas, embeddings)
        return len(chunk_metas)