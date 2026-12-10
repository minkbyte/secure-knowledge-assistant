import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

os.environ.setdefault("LLM_PROVIDER", "extractive")

from app.agent.graph import run_agent  # noqa: E402
from app.models.schemas import AuthContext, Team  # noqa: E402


def main():
    dataset = json.loads((ROOT / "evaluation" / "dataset.json").read_text(encoding="utf-8"))
    correct = 0
    citation_ok = 0
    for item in dataset:
        auth = AuthContext(team=Team(item["team"]))
        resp = run_agent(item["question"], auth)
        if item["expected_answer_contains"].lower() in resp.answer.lower():
            correct += 1
        if resp.citations and resp.citations[0].document_id == item["expected_document_id"]:
            citation_ok += 1

    n = len(dataset)
    report = {
        "cases": n,
        "answer_contains_expected_rate": round(correct / n, 3),
        "primary_citation_accuracy": round(citation_ok / n, 3),
    }
    print(json.dumps(report, indent=2))
    (ROOT / "evaluation" / "answer_metrics.json").write_text(json.dumps(report, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()