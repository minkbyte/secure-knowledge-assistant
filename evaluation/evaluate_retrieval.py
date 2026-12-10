import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.models.schemas import AuthContext, Team  # noqa: E402
from app.retrieval.retriever import SecureRetriever  # noqa: E402


def main():
    os.environ.setdefault("DOCUMENTS_ROOT", str(ROOT / "documents"))
    os.environ.setdefault("VECTOR_DB_PATH", str(ROOT / "data" / "chroma"))
    dataset = json.loads((ROOT / "evaluation" / "dataset.json").read_text(encoding="utf-8"))
    retriever = SecureRetriever()

    hits = 0
    rr_sum = 0.0
    for item in dataset:
        auth = AuthContext(team=Team(item["team"]))
        results = retriever.search(auth, item["question"])
        found_rank = None
        for idx, row in enumerate(results, start=1):
            meta = row.get("metadata") or {}
            if meta.get("document_id") == item["expected_document_id"]:
                found_rank = idx
                break
        if found_rank == 1:
            hits += 1
        if found_rank is not None:
            rr_sum += 1.0 / found_rank

    n = len(dataset)
    precision_at_5 = hits / n
    mrr = rr_sum / n
    report = {
        "cases": n,
        "precision_at_1": round(precision_at_5, 3),
        "mrr": round(mrr, 3),
    }
    print(json.dumps(report, indent=2))
    (ROOT / "evaluation" / "retrieval_metrics.json").write_text(json.dumps(report, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()