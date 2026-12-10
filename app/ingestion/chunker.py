import tiktoken

from app.config.settings import get_settings
from app.ingestion.parser import ParsedSection


def _encoding():
    try:
        return tiktoken.get_encoding("cl100k_base")
    except Exception:
        return None


def _token_len(text: str) -> int:
    enc = _encoding()
    if enc is None:
        return max(1, len(text) // 4)
    return len(enc.encode(text))


def chunk_section(
    section: ParsedSection,
    document_id: str,
    chunk_size: int | None = None,
    chunk_overlap: int | None = None,
) -> list[tuple[str, str]]:
    settings = get_settings()
    chunk_size = chunk_size or settings.chunk_size
    chunk_overlap = chunk_overlap or settings.chunk_overlap

    text = section.content.strip()
    if not text:
        return []

    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks: list[str] = []
    current: list[str] = []

    def flush():
        if current:
            chunks.append("\n\n".join(current))

    for para in paragraphs:
        candidate = "\n\n".join([*current, para]) if current else para
        if _token_len(candidate) <= chunk_size:
            current.append(para)
        else:
            flush()
            if _token_len(para) <= chunk_size:
                current = [para]
            else:
                words = para.split()
                buf: list[str] = []
                for w in words:
                    test = " ".join([*buf, w])
                    if _token_len(test) <= chunk_size:
                        buf.append(w)
                    else:
                        if buf:
                            chunks.append(" ".join(buf))
                        buf = [w]
                if buf:
                    current = [" ".join(buf)]

    flush()

    if chunk_overlap <= 0 or len(chunks) <= 1:
        return [(f"{document_id}_{section.section_id}_chunk_{i+1}", c) for i, c in enumerate(chunks)]

    overlapped: list[tuple[str, str]] = []
    prev_tail = ""
    for i, chunk in enumerate(chunks):
        if prev_tail:
            merged = f"{prev_tail}\n\n{chunk}".strip()
            if _token_len(merged) <= chunk_size + chunk_overlap:
                chunk = merged
        overlapped.append((f"{document_id}_{section.section_id}_chunk_{i+1}", chunk))
        words = chunk.split()
        tail_words: list[str] = []
        while words and _token_len(" ".join(tail_words)) < chunk_overlap:
            tail_words.insert(0, words.pop())
        prev_tail = " ".join(tail_words)

    return overlapped