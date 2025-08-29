"""Tests for base classes."""

from occt_rag.src.core.base import Document
from occt_rag.src.data.models import DocumentMetadata, DocumentType


class TestDocument:
    """Test cases for Document class."""

    def test_document_creation(self):
        """Test document creation."""
        doc = Document(content="Test content", metadata={"type": "test"}, id="test_001")

        assert doc.content == "Test content"
        assert doc.metadata == {"type": "test"}
        assert doc.id == "test_001"
        assert doc.embedding is None

    def test_document_with_embedding(self):
        """Test document with embedding."""
        embedding = [0.1, 0.2, 0.3]
        doc = Document(content="Test content", metadata={}, embedding=embedding)

        assert doc.embedding == embedding

    def test_document_minimal(self):
        """Test document with minimal required fields."""
        doc = Document(content="Test content")

        assert doc.content == "Test content"
        assert doc.metadata == {}
        assert doc.id is None
        assert doc.embedding is None


class TestDocumentMetadata:
    """Test cases for DocumentMetadata class."""

    def test_metadata_creation(self):
        """Test metadata creation."""
        metadata = DocumentMetadata(
            document_type=DocumentType.DOCUMENTATION, language="cpp"
        )

        assert metadata.document_type == DocumentType.DOCUMENTATION
        assert metadata.language == "cpp"
        assert isinstance(metadata.tags, list)
        assert len(metadata.tags) == 0

    def test_metadata_with_tags(self):
        """Test metadata with tags."""
        tags = ["occt", "documentation", "cpp"]
        metadata = DocumentMetadata(document_type=DocumentType.HEADER, tags=tags)

        assert metadata.tags == tags
        assert metadata.document_type == DocumentType.HEADER
