from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: str = "development"
    app_name: str = "secure-knowledge-assistant"

    llm_provider: str = "ollama"
    llm_model: str = "llama3.2:3b"
    llm_api_key: str = ""
    ollama_base_url: str = "http://localhost:11434"

    embedding_provider: str = "local"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"

    vector_db_path: Path = Path("./data/chroma")
    audit_log_path: Path = Path("./data/audit.log")
    documents_root: Path = Path("./documents")

    hr_api_key: str = ""
    finance_api_key: str = ""
    it_api_key: str = ""

    chunk_size: int = 800
    chunk_overlap: int = 120

    retrieval_top_k: int = 10
    rerank_top_k: int = 5
    relevance_threshold: float = 0.35

    log_level: str = "INFO"

    mcp_transport: str = Field(default="stdio", description="stdio for Claude Desktop")


@lru_cache
def get_settings() -> Settings:
    return Settings()