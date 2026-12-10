import os
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session", autouse=True)
def _test_env(tmp_path_factory):
    data_dir = tmp_path_factory.mktemp("ska_data")
    os.environ["APP_ENV"] = "test"
    os.environ["LLM_PROVIDER"] = "extractive"
    os.environ["VECTOR_DB_PATH"] = str(data_dir / "chroma")
    os.environ["AUDIT_LOG_PATH"] = str(data_dir / "audit.log")
    os.environ["DOCUMENTS_ROOT"] = str(ROOT / "documents")
    os.environ["HR_API_KEY"] = "test-hr-key"
    os.environ["FINANCE_API_KEY"] = "test-finance-key"
    os.environ["IT_API_KEY"] = "test-it-key"
    os.environ["RELEVANCE_THRESHOLD"] = "0.1"

    from app.config.settings import get_settings

    get_settings.cache_clear()

    from app.ingestion.pipeline import IngestionPipeline

    IngestionPipeline().ingest_manifest(ROOT / "documents")

    yield

    get_settings.cache_clear()