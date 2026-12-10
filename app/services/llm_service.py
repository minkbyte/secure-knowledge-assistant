import json
import re

import httpx

from app.config.settings import get_settings

REFUSAL_TEXT = "I don't know based on the available knowledge sources."


class LLMService:
    def __init__(self):
        self.settings = get_settings()

    def generate_json_answer(self, question: str, evidence: list[dict]) -> dict:
        prompt = self._build_prompt(question, evidence)
        if self.settings.llm_provider == "extractive":
            return self._extractive_answer(question, evidence)
        if self.settings.llm_provider == "ollama":
            try:
                return self._ollama_json(prompt)
            except Exception:
                if self.settings.app_env == "test":
                    return self._extractive_answer(question, evidence)
                raise
        return self._extractive_answer(question, evidence)

    def rewrite_query(self, question: str, prior_results: list[dict]) -> str:
        snippets = "\n".join(r.get("content", "")[:200] for r in prior_results[:3])
        prompt = (
            f"Rewrite this search query to improve retrieval. Keep the same intent.\n"
            f"Original question: {question}\n"
            f"Context snippets:\n{snippets}\n"
            f"Return only the rewritten query text."
        )
        if self.settings.llm_provider == "ollama":
            try:
                text = self._ollama_text(prompt)
                return text.strip() or question
            except Exception:
                pass
        return f"{question} policy procedure guidelines"

    def check_relevance(self, question: str, chunks: list[dict]) -> bool:
        if not chunks:
            return False
        top_score = max(c.get("score", 0) for c in chunks)
        if top_score >= self.settings.relevance_threshold:
            return True
        q_tokens = set(question.lower().split())
        for c in chunks[:3]:
            content_tokens = set(c.get("content", "").lower().split())
            overlap = len(q_tokens & content_tokens)
            if overlap >= 2:
                return True
        return False

    def _build_prompt(self, question: str, evidence: list[dict]) -> str:
        blocks = []
        for idx, item in enumerate(evidence, start=1):
            meta = item.get("metadata") or {}
            blocks.append(
                f"[{idx}] document_id={meta.get('document_id')} section_id={meta.get('section_id')} "
                f"title={meta.get('section_title')}\n{item.get('content', '')}"
            )
        evidence_text = "\n\n".join(blocks)
        return (
            "Answer ONLY using the evidence below. If evidence is insufficient, set status to not_found "
            "and answer to the refusal phrase.\n"
            "Return strict JSON: "
            '{"answer":"...", "status":"answered|not_found", "citation_indexes":[1,2]}\n'
            f"Refusal phrase: {REFUSAL_TEXT}\n"
            f"Question: {question}\n"
            f"Evidence:\n{evidence_text}"
        )

    def _ollama_json(self, prompt: str) -> dict:
        text = self._ollama_text(prompt)
        return self._parse_json_response(text)

    def _ollama_text(self, prompt: str) -> str:
        url = f"{self.settings.ollama_base_url.rstrip('/')}/api/generate"
        payload = {"model": self.settings.llm_model, "prompt": prompt, "stream": False}
        with httpx.Client(timeout=120.0) as client:
            resp = client.post(url, json=payload)
            resp.raise_for_status()
            data = resp.json()
        return data.get("response", "")

    def _parse_json_response(self, text: str) -> dict:
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if not match:
            return {"answer": REFUSAL_TEXT, "status": "not_found", "citation_indexes": []}
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            return {"answer": REFUSAL_TEXT, "status": "not_found", "citation_indexes": []}

    def _extractive_answer(self, question: str, evidence: list[dict]) -> dict:
        if not evidence:
            return {"answer": REFUSAL_TEXT, "status": "not_found", "citation_indexes": []}
        best = evidence[0]
        content = best.get("content", "").strip()
        sentences = re.split(r"(?<=[.!?])\s+", content)
        answer = sentences[0] if sentences else content[:300]
        if len(answer) < 20 and len(sentences) > 1:
            answer = " ".join(sentences[:2])
        return {"answer": answer, "status": "answered", "citation_indexes": [1]}


def get_llm_service() -> LLMService:
    return LLMService()