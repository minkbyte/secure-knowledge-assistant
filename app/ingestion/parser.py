import re
from dataclasses import dataclass
from pathlib import Path

import fitz
from docx import Document


@dataclass
class ParsedSection:
    section_id: str
    section_title: str
    content: str
    page_number: int | None = None


@dataclass
class ParsedDocument:
    sections: list[ParsedSection]


_HEADING_RE = re.compile(r"^(#{1,3})\s+(.+)$", re.MULTILINE)


def _split_text_sections(text: str) -> list[ParsedSection]:
    sections: list[ParsedSection] = []
    matches = list(_HEADING_RE.finditer(text))
    if not matches:
        body = text.strip()
        if body:
            sections.append(ParsedSection("section_1", "Introduction", body))
        return sections

    for idx, match in enumerate(matches):
        start = match.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        title = match.group(2).strip()
        body = text[start:end].strip()
        if body:
            sections.append(ParsedSection(f"section_{idx + 1}", title, body))
    return sections


def parse_txt(path: Path) -> ParsedDocument:
    text = path.read_text(encoding="utf-8")
    return ParsedDocument(sections=_split_text_sections(text))


def parse_pdf(path: Path) -> ParsedDocument:
    doc = fitz.open(path)
    full_text_parts: list[str] = []
    page_map: list[int] = []
    for page_idx, page in enumerate(doc):
        page_text = page.get_text("text")
        full_text_parts.append(page_text)
        page_map.extend([page_idx + 1] * len(page_text))
    doc.close()
    text = "\n".join(full_text_parts)
    sections = _split_text_sections(text)
    return ParsedDocument(sections=sections)


def parse_docx(path: Path) -> ParsedDocument:
    doc = Document(path)
    lines: list[str] = []
    for para in doc.paragraphs:
        text = para.text.strip()
        if not text:
            continue
        style = (para.style.name or "").lower()
        if "heading" in style:
            level = 2
            for ch in style:
                if ch.isdigit():
                    level = int(ch)
                    break
            lines.append("#" * min(level, 3) + " " + text)
        else:
            lines.append(text)
    return ParsedDocument(sections=_split_text_sections("\n".join(lines)))


def parse_document(path: Path) -> ParsedDocument:
    suffix = path.suffix.lower()
    if suffix == ".txt":
        return parse_txt(path)
    if suffix == ".pdf":
        return parse_pdf(path)
    if suffix == ".docx":
        return parse_docx(path)
    raise ValueError(f"Unsupported document format: {suffix}")