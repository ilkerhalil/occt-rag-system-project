"""Custom exceptions for OCCT RAG system."""


class OCCTRAGError(Exception):
    """Base exception for OCCT RAG system."""

    def __init__(self, message: str, details: str = None) -> None:
        """Initialize the exception.

        Args:
            message: Error message
            details: Additional error details
        """
        self.message = message
        self.details = details
        super().__init__(self.message)


class ConfigurationError(OCCTRAGError):
    """Raised when there's a configuration error."""

    pass


class DocumentLoadError(OCCTRAGError):
    """Raised when document loading fails."""

    pass


class DocumentProcessError(OCCTRAGError):
    """Raised when document processing fails."""

    pass


class VectorStoreError(OCCTRAGError):
    """Raised when vector store operations fail."""

    pass


class EmbeddingError(OCCTRAGError):
    """Raised when embedding generation fails."""

    pass


class RepositoryError(OCCTRAGError):
    """Raised when repository operations fail."""

    pass


class QueryError(OCCTRAGError):
    """Raised when query execution fails."""

    pass


class ModelError(OCCTRAGError):
    """Raised when model operations fail."""

    pass
