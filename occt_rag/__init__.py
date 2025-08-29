"""OCCT RAG System - A local RAG system for Open CASCADE Technology documentation and code."""

__version__ = "0.1.0"
__author__ = "OCCT RAG Developer"
__email__ = "developer@example.com"

# Import main components
try:
    from occt_rag.src.config.settings import OCCTRAGSettings
    from occt_rag.src.core.base import Document, DocumentLoader, DocumentProcessor, VectorStore
    from occt_rag.src.data.discovery import DocumentDiscovery, FileFilter
    from occt_rag.src.data.repository import OCCTRepository
    from occt_rag.src.utils.progress import progress_tracker

    __all__ = [
        "OCCTRAGSettings",
        "Document",
        "DocumentLoader",
        "DocumentProcessor",
        "VectorStore",
        "OCCTRepository",
        "DocumentDiscovery",
        "FileFilter",
        "progress_tracker",
    ]
except ImportError as e:
    # Handle missing dependencies gracefully
    print(f"Warning: Some components could not be imported: {e}")
    __all__ = []
