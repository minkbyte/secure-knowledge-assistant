from functools import lru_cache

from sentence_transformers import CrossEncoder

from app.config.settings import get_settings

DEFAULT_RERANKER = "cross-encoder/ms-marco-MiniLM-L-6-v2"


class Reranker:
    def __init__(self, model_name: str = DEFAULT_RERANKER):
        self.model_name = model_name
        self._model: CrossEncoder | None = None

    @property
    def model(self) -> CrossEncoder:
        if self._model is None:
            self._model = CrossEncoder(self.model_name)
        return self._model

    def rerank(self, query: str, items: list[dict], top_k: int) -> list[dict]:
        if not items:
            return []
        pairs = [(query, item["content"]) for item in items]
        scores = self.model.predict(pairs)
        ranked = sorted(zip(items, scores), key=lambda x: float(x[1]), reverse=True)
        output: list[dict] = []
        for item, score in ranked[:top_k]:
            enriched = dict(item)
            enriched["rerank_score"] = float(score)
            output.append(enriched)
        return output


@lru_cache
def get_reranker() -> Reranker:
    return Reranker()