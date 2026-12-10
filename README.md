# Secure Knowledge Assistant

AI-powered, **team-scoped** knowledge retrieval for HR, Finance, and IT documents. Answers are grounded in internal documents with **section-level citations**, refuse when evidence is missing, and enforce **server-side** access control (never via prompts).

## Problem

Employees struggle to find accurate policy and runbook information; some documents are restricted by department. This project provides:

- Natural-language Q&A over ~40-style document sets (synthetic samples included)
- **MCP tools** for Claude Desktop and other MCP clients
- **REST API** (`POST /ask`) for internal apps
- LangGraph orchestration with one optional query rewrite

## Key features

- Section-aware chunking (TXT/PDF/DOCX)
- Local **free** embeddings (`sentence-transformers/all-MiniLM-L6-v2`)
- ChromaDB vector search + cross-encoder reranking
- API key → team authentication (`HR`, `Finance`, `IT`)
- Metadata filters **before** retrieval (no “retrieve everything then ask the LLM”)
- Audit logging without API keys or chunk bodies

## Free / no paid API setup

| Component | Default (free) |
|---|---|
| Embeddings | Local Sentence Transformers |
| Reranking | Local `cross-encoder/ms-marco-MiniLM-L-6-v2` |
| LLM in Docker | `LLM_PROVIDER=extractive` (evidence-based answers) |
| LLM optional | **Ollama** locally (`llm3.2:3b`) — no cloud key |

Cloud paid keys are **optional** only.

## Architecture

```mermaid
flowchart TB
  Docs[Document sources] --> Ingest[Ingestion pipeline]
  Ingest --> Chroma[(ChromaDB)]
  Client[MCP client / REST client] --> Auth[API key auth]
  Auth --> Retrieval[Secure retrieval + rerank]
  Chroma --> Retrieval
  Retrieval --> Agent[LangGraph agent]
  Agent --> Response[Answer + citations]
  Response --> Audit[Audit logs]
```

### LangGraph workflow

```mermaid
flowchart TD
  A[Analyze question] --> B[Search knowledge]
  B --> C{Relevant?}
  C -->|Yes| D[Generate answer]
  C -->|No| E{Rewritten?}
  E -->|No| F[Rewrite query]
  F --> G[Search again]
  G --> H{Relevant?}
  H -->|Yes| D
  H -->|No| I[Refuse]
  E -->|Yes| I
  D --> J[Validate citations]
  J --> K[END]
  I --> K
```

## Project structure

See BRD layout under `app/`, `documents/`, `evaluation/`, `scripts/`, and `tests/`.

## Prerequisites

- Docker Desktop (recommended), **or** Python 3.11+
- For Ollama mode: [Ollama](https://ollama.com/) installed locally

## Configuration

```bash
cp .env.example .env
```

Edit team API keys and paths. Defaults use local models only.

## Docker (recommended)

```bash
docker compose up --build
```

- API: http://localhost:8000  
- OpenAPI: http://localhost:8000/docs  
- Vector data: `./data/chroma` (persisted volume)

First startup runs `scripts/ingest_documents.py` automatically.

### Optional Ollama profile

```bash
docker compose --profile ollama up --build
```

Set in `.env`:

```env
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://ollama:11434
```

Pull a model inside the Ollama container: `ollama pull llama3.2:3b`

## Document ingestion (manual)

```bash
python -m venv .venv
.venv\Scripts\activate   # Windows
pip install -r requirements.txt
python scripts/ingest_documents.py
```

Add entries to `documents/manifest.json` and place files under `documents/{hr,finance,it,public}/`.

## REST API example

```bash
curl -X POST http://localhost:8000/ask ^
  -H "Content-Type: application/json" ^
  -H "X-API-Key: hr-dev-key-change-me" ^
  -d "{\"question\": \"What is the annual leave entitlement?\"}"
```

**Response (example):**

```json
{
  "status": "answered",
  "answer": "Employees are entitled to 24 days of annual leave per calendar year.",
  "citations": [
    {
      "document_name": "Employee Leave Policy",
      "document_id": "hr_policy_001",
      "section_id": "section_2",
      "section_title": "Annual Leave",
      "page_number": null,
      "version": "1.2"
    }
  ]
}
```

Invalid or missing API keys return **401**.

## MCP server (Claude Desktop)

The MCP server uses **stdio** and resolves team from the `SKA_API_KEY` environment variable (never from tool arguments).

**Tools:** `search_knowledge`, `get_document_section`, `list_sources`

Example `claude_desktop_config.json` fragment:

```json
{
  "mcpServers": {
    "secure-knowledge-assistant": {
      "command": "python",
      "args": ["-m", "app.mcp.server"],
      "cwd": "C:\\path\\to\\secure-knowledge-assistant",
      "env": {
        "SKA_API_KEY": "hr-dev-key-change-me",
        "VECTOR_DB_PATH": "C:\\path\\to\\secure-knowledge-assistant\\data\\chroma",
        "DOCUMENTS_ROOT": "C:\\path\\to\\secure-knowledge-assistant\\documents",
        "LLM_PROVIDER": "extractive"
      }
    }
  }
}
```

Run ingestion before connecting MCP.

## Authentication and authorization

| Team | Accessible `team` metadata |
|---|---|
| HR | `HR`, `PUBLIC` |
| Finance | `Finance`, `PUBLIC` |
| IT | `IT`, `PUBLIC` |

Restricted documents behave like **not found** (`get_document_section`, search, and `/ask`).

## Testing

```bash
pytest
```

Security tests cover cross-team access, generic not-found behavior, and missing API keys.

## Evaluation

```bash
python scripts/ingest_documents.py
python evaluation/evaluate_retrieval.py
python evaluation/evaluate_answers.py
```

See `evaluation/evaluation_report.md` and generated `*_metrics.json` files.

## Security notes

- Authorization is enforced in `app/auth` and `app/retrieval` only.
- API keys are hashed at lookup time; raw keys are not logged.
- Audit logs store team, tool, query, and outcome — not document bodies.
- Treat user questions and document text as untrusted (prompt-injection aware prompts).

## License

MIT — see [LICENSE](LICENSE).