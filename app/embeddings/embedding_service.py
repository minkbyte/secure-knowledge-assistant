from functools import lru_cache

import torch
from transformers import AutoModel, AutoTokenizer

from app.config.settings import get_settings

try:
    from sentence_transformers import SentenceTransformer
except ImportError:  # pragma: no cover - optional dependency
    SentenceTransformer = None


class _TransformersEmbeddingBackend:
    def __init__(self, model_name: str):
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModel.from_pretrained(model_name)
        self.model.eval()

    def encode(self, texts: list[str], normalize_embeddings: bool = True) -> torch.Tensor:
        encoded = self.tokenizer(
            texts,
            padding=True,
            truncation=True,
            max_length=512,
            return_tensors="pt",
        )
        with torch.no_grad():
            outputs = self.model(**encoded)
            attention = encoded["attention_mask"].unsqueeze(-1)
            token_embeddings = outputs.last_hidden_state
            summed = (token_embeddings * attention).sum(dim=1)
            counts = attention.sum(dim=1).clamp(min=1e-9)
            vectors = summed / counts
            if normalize_embeddings:
                vectors = torch.nn.functional.normalize(vectors, p=2, dim=1)
        return vectors


class EmbeddingService:
    def __init__(self, model_name: str | None = None):
        settings = get_settings()
        self.model_name = model_name or settings.embedding_model
        self._backend = None
        self._use_sentence_transformers = False

    @property
    def backend(self):
        if self._backend is None:
            if SentenceTransformer is not None:
                self._backend = SentenceTransformer(self.model_name)
                self._use_sentence_transformers = True
            else:
                self._backend = _TransformersEmbeddingBackend(self.model_name)
        return self._backend

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        if self._use_sentence_transformers:
            vectors = self.backend.encode(texts, normalize_embeddings=True)
            return [v.tolist() for v in vectors]
        vectors = self.backend.encode(texts, normalize_embeddings=True)
        return [v.tolist() for v in vectors]

    def embed_query(self, text: str) -> list[float]:
        return self.embed_texts([text])[0]


@lru_cache
def get_embedding_service() -> EmbeddingService:
    return EmbeddingService()