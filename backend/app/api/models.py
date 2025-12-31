from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


class Citation(BaseModel):
    """Citation model for source references"""
    document: str
    page: Optional[int] = None
    section: Optional[str] = None
    relevance_score: float
    excerpt: str


class QueryRequest(BaseModel):
    """Request model for research queries"""
    query: str = Field(..., min_length=3, max_length=1000, description="Research question")
    top_k: int = Field(default=5, ge=1, le=20, description="Number of sources to retrieve")
    confidence_threshold: float = Field(default=0.7, ge=0.0, le=1.0, description="Minimum confidence score")
    stream: bool = Field(default=False, description="Enable streaming responses")


class QueryResponse(BaseModel):
    """Response model for research queries"""
    answer: str
    citations: List[Citation]
    confidence: float
    reasoning_trace: List[Dict[str, Any]]
    follow_up_questions: List[str]
    metadata: Dict[str, Any]


class DocumentUploadResponse(BaseModel):
    """Response model for document uploads"""
    document_id: str
    filename: str
    status: str
    chunks_created: int


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    timestamp: datetime
    version: str
