from pathlib import Path

import chromadb

from app.config.settings import get_settings
from app.models.schemas import ChunkMetadata


class VectorStore:
    COLLECTION_NAME = "knowledge_chunks"

    def __init__(self, path: Path | None = None):
        settings = get_settings()
        self.path = path or settings.vector_db_path
        self.path.mkdir(parents=True, exist_ok=True)
        self.client = chromadb.PersistentClient(path=str(self.path))
        self.collection = self.client.get_or_create_collection(
            name=self.COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )

    def upsert_chunks(self, chunks: list[ChunkMetadata], embeddings: list[list[float]]) -> None:
        ids = [c.chunk_id for c in chunks]
        documents = [c.content for c in chunks]
        metadatas = [c.chroma_metadata() for c in chunks]
        self.collection.upsert(ids=ids, documents=documents, embeddings=embeddings, metadatas=metadatas)

    def query(
        self,
        query_embedding: list[float],
        where: dict,
        n_results: int,
    ) -> list[dict]:
        result = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=where,
            include=["documents", "metadatas", "distances"],
        )
        ids = result.get("ids", [[]])[0]
        documents = result.get("documents", [[]])[0]
        metadatas = result.get("metadatas", [[]])[0]
        distances = result.get("distances", [[]])[0]
        rows: list[dict] = []
        for i, chunk_id in enumerate(ids):
            meta = metadatas[i] or {}
            distance = distances[i] if i < len(distances) else 1.0
            score = max(0.0, 1.0 - float(distance))
            rows.append(
                {
                    "chunk_id": chunk_id,
                    "content": documents[i],
                    "metadata": meta,
                    "score": score,
                }
            )
        return rows

    def _allowed_teams_from_where(self, where: dict) -> set[str] | None:
        team_filter = where.get("team")
        if isinstance(team_filter, str):
            return {team_filter}
        if isinstance(team_filter, dict) and "$in" in team_filter:
            return set(team_filter["$in"])
        return None

    def get_chunk_ids_for_section(self, document_id: str, section_id: str, where: dict) -> list[dict]:
        got = self.collection.get(
            where={"document_id": document_id, "section_id": section_id},
            include=["documents", "metadatas"],
        )
        allowed_teams = self._allowed_teams_from_where(where)
        rows: list[dict] = []
        for i, chunk_id in enumerate(got.get("ids", [])):
            meta = got["metadatas"][i] or {}
            if allowed_teams is not None and meta.get("team") not in allowed_teams:
                continue
            rows.append(
                {
                    "chunk_id": chunk_id,
                    "content": got["documents"][i],
                    "metadata": meta,
                    "score": 1.0,
                }
            )
        return rows

    def list_documents(self, where: dict) -> list[dict]:
        got = self.collection.get(where=where, include=["metadatas"])
        seen: dict[str, dict] = {}
        for meta in got.get("metadatas", []):
            if not meta:
                continue
            doc_id = meta.get("document_id")
            if not doc_id or doc_id in seen:
                continue
            seen[doc_id] = meta
        return list(seen.values())