"""Data models for OCCT RAG system."""

from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class DocumentType(str, Enum):
    """Document type enumeration."""

    DOCUMENTATION = "documentation"
    EXAMPLE = "example"
    HEADER = "header"
    SOURCE = "source"
    README = "readme"
    TEST = "test"
    TUTORIAL = "tutorial"
    REFERENCE = "reference"


class ProcessingStatus(str, Enum):
    """Processing status enumeration."""

    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


class FileInfo(BaseModel):
    """File information model."""

    path: Path = Field(..., description="File path")
    size: int = Field(..., description="File size in bytes")
    modified_time: datetime = Field(..., description="Last modified time")
    document_type: DocumentType = Field(..., description="Document type")
    encoding: Optional[str] = Field(None, description="File encoding")

    class Config:
        """Pydantic configuration."""

        arbitrary_types_allowed = True


class DocumentMetadata(BaseModel):
    """Document metadata model."""

    source_path: Optional[Path] = Field(None, description="Source file path")
    document_type: DocumentType = Field(..., description="Document type")
    language: Optional[str] = Field(None, description="Programming language")
    size: Optional[int] = Field(None, description="Document size")
    created_at: datetime = Field(
        default_factory=datetime.now, description="Creation time"
    )
    modified_at: Optional[datetime] = Field(None, description="Last modification time")
    processing_status: ProcessingStatus = Field(
        default=ProcessingStatus.PENDING, description="Processing status"
    )
    chunk_index: Optional[int] = Field(
        None, description="Chunk index for split documents"
    )
    parent_id: Optional[str] = Field(None, description="Parent document ID")
    tags: List[str] = Field(default_factory=list, description="Document tags")
    extra: Dict[str, Any] = Field(default_factory=dict, description="Extra metadata")

    class Config:
        """Pydantic configuration."""

        arbitrary_types_allowed = True


class SearchResult(BaseModel):
    """Search result model."""

    document_id: str = Field(..., description="Document ID")
    content: str = Field(..., description="Document content")
    metadata: DocumentMetadata = Field(..., description="Document metadata")
    score: float = Field(..., description="Similarity score")

    class Config:
        """Pydantic configuration."""

        arbitrary_types_allowed = True


class QueryRequest(BaseModel):
    """Query request model."""

    query: str = Field(..., description="Search query")
    k: int = Field(default=5, description="Number of results to return")
    filter_metadata: Optional[Dict[str, Any]] = Field(
        None, description="Metadata filters"
    )
    similarity_threshold: Optional[float] = Field(
        None, description="Minimum similarity threshold"
    )

    class Config:
        """Pydantic configuration."""

        validate_assignment = True


class QueryResponse(BaseModel):
    """Query response model."""

    query: str = Field(..., description="Original query")
    results: List[SearchResult] = Field(..., description="Search results")
    total_results: int = Field(..., description="Total number of results")
    processing_time: float = Field(..., description="Processing time in seconds")

    class Config:
        """Pydantic configuration."""

        arbitrary_types_allowed = True


class RepositoryInfo(BaseModel):
    """Repository information model."""

    url: str = Field(..., description="Repository URL")
    local_path: Path = Field(..., description="Local repository path")
    current_commit: Optional[str] = Field(None, description="Current commit hash")
    current_branch: Optional[str] = Field(None, description="Current branch")
    last_updated: Optional[datetime] = Field(None, description="Last update time")
    is_valid: bool = Field(default=False, description="Whether repository is valid")

    class Config:
        """Pydantic configuration."""

        arbitrary_types_allowed = True


class ProcessingStats(BaseModel):
    """Processing statistics model."""

    total_files: int = Field(default=0, description="Total number of files")
    processed_files: int = Field(default=0, description="Number of processed files")
    failed_files: int = Field(default=0, description="Number of failed files")
    skipped_files: int = Field(default=0, description="Number of skipped files")
    total_documents: int = Field(default=0, description="Total number of documents")
    total_chunks: int = Field(default=0, description="Total number of chunks")
    processing_time: float = Field(default=0.0, description="Total processing time")
    start_time: Optional[datetime] = Field(None, description="Processing start time")
    end_time: Optional[datetime] = Field(None, description="Processing end time")

    class Config:
        """Pydantic configuration."""

        arbitrary_types_allowed = True
