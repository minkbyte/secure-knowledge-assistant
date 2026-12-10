from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class Team(str, Enum):
    HR = "HR"
    FINANCE = "Finance"
    IT = "IT"
    PUBLIC = "PUBLIC"


class AccessLevel(str, Enum):
    RESTRICTED = "restricted"
    PUBLIC = "public"


class AuthContext(BaseModel):
    team: Team
    authenticated: bool = True


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=4000)


class Citation(BaseModel):
    document_name: str
    document_id: str
    section_id: str
    section_title: str
    page_number: int | None = None
    version: str = "1.0"


class AskResponse(BaseModel):
    status: str
    answer: str
    citations: list[Citation] = Field(default_factory=list)


class SearchResult(BaseModel):
    document_name: str
    document_id: str
    section_id: str
    section_title: str
    content: str
    page_number: int | None = None
    relevance_score: float


class SearchKnowledgeResponse(BaseModel):
    results: list[SearchResult]


class DocumentSectionResponse(BaseModel):
    document_name: str
    section_title: str
    content: str
    version: str
    page_number: int | None = None


class SourceInfo(BaseModel):
    document_id: str
    document_name: str
    document_type: str
    version: str
    effective_date: str


class ListSourcesResponse(BaseModel):
    sources: list[SourceInfo]


class ChunkMetadata(BaseModel):
    document_id: str
    document_name: str
    section_id: str
    section_title: str
    team: str
    access_level: str
    version: str
    effective_date: str
    document_type: str
    chunk_id: str
    page_number: int | None = None
    content: str

    def chroma_metadata(self) -> dict[str, Any]:
        meta = self.model_dump()
        if meta.get("page_number") is None:
            meta.pop("page_number", None)
        return meta


class AuditOutcome(str, Enum):
    SUCCESS = "success"
    NOT_FOUND = "not_found"
    UNAUTHORIZED = "unauthorized"
    ERROR = "error"