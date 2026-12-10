from functools import lru_cache

from app.config.settings import get_settings
from app.embeddings.embedding_service import get_embedding_service

DEFAULT_RERANKER = "cross-encoder/ms-marco-MiniLM-L-6-v2"

try:
    from sentence_transformers import CrossEncoder
except ImportError:  # pragma: no cover - optional dependency
    CrossEncoder = None


class Reranker:
    def __init__(self, model_name: str = DEFAULT_RERANKER):
        self.model_name = model_name
        self._model = None

    @property
    def model(self):
        if self._model is None and CrossEncoder is not None:
            self._model = CrossEncoder(self.model_name)
        return self._model

    def rerank(self, query: str, items: list[dict], top_k: int) -> list[dict]:
        if not items:
            return []
        if self.model is not None:
            pairs = [(query, item["content"]) for item in items]
            scores = self.model.predict(pairs)
            ranked = sorted(zip(items, scores), key=lambda x: float(x[1]), reverse=True)
        else:
            embedder = get_embedding_service()
            query_vec = embedder.embed_query(query)
            ranked = []
            for item in items:
                doc_vec = embedder.embed_query(item["content"][:1000])
                score = sum(a * b for a, b in zip(query_vec, doc_vec))
                ranked.append((item, score))
            ranked.sort(key=lambda x: float(x[1]), reverse=True)

        output: list[dict] = []
        for item, score in ranked[:top_k]:
            enriched = dict(item)
            enriched["rerank_score"] = float(score)
            output.append(enriched)
        return output


@lru_cache
def get_reranker() -> Reranker:
    return Reranker()