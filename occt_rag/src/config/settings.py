"""Pydantic settings for OCCT RAG system."""

from pathlib import Path
from typing import Optional

from pydantic_settings import BaseSettings


class OCCTRAGSettings(BaseSettings):
    """Configuration settings for OCCT RAG system."""

    # Paths
    project_root: Path = Path.cwd()
    occt_repo_path: Path = Path("./OCCT")
    vector_db_path: Path = Path("./occt_chroma_db")
    cache_dir: Path = Path("./cache")

    # Models
    embedding_model: str = "all-MiniLM-L6-v2"
    llm_model: str = "llama3.1"
    ollama_base_url: str = "http://localhost:11434"

    # Processing
    chunk_size: int = 1000
    chunk_overlap: int = 200
    batch_size: int = 32

    # Query settings
    max_context_length: int = 4000
    default_k: int = 5
    similarity_threshold: float = 0.7

    # Logging
    log_level: str = "INFO"
    log_file: Optional[str] = None

    class Config:
        """Pydantic configuration."""

        env_file = ".env"
        env_prefix = "OCCT_RAG_"
        case_sensitive = False
