import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.ingestion.pipeline import IngestionPipeline  # noqa: E402


def main():
    pipeline = IngestionPipeline()
    count = pipeline.ingest_manifest()
    print(f"Ingested {count} chunks from manifest documents.")


if __name__ == "__main__":
    main()