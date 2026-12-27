from pydantic import BaseModel, HttpUrl
from typing import Optional, List
from enum import Enum

class EvidenceSourceType(str, Enum):
    ACADEMIC = "academic"
    GOVERNMENT = "government"
    CORPORATE = "corporate"
    NEWS = "news"
    OTHER = "other"

class EvidenceModel(BaseModel):
    evidence_id: str
    source_id: str
    claim: str
    snippet: str
    relevance_score: float # 0.0 - 1.0
    quality_score: float   # 0.0 - 1.0
    url: HttpUrl
    source_title: str
    publication_date: Optional[str] = None
    source_type: EvidenceSourceType
    contradictions: Optional[List[str]] = None
