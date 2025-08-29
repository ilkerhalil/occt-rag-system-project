"""Tests for utility helpers."""

from pathlib import Path

from occt_rag.src.utils.helpers import (
    batch_items,
    chunk_text,
    clean_text,
    format_bytes,
    format_time,
    generate_document_id,
    validate_file_extension,
)


class TestHelpers:
    """Test cases for utility helpers."""

    def test_generate_document_id(self):
        """Test document ID generation."""
        content = "test content"
        doc_id = generate_document_id(content)

        assert isinstance(doc_id, str)
        assert len(doc_id) == 16

        # Same content should generate same ID
        doc_id2 = generate_document_id(content)
        assert doc_id == doc_id2

    def test_generate_document_id_with_metadata(self):
        """Test document ID generation with metadata."""
        content = "test content"
        metadata = {"type": "test", "source": "file.txt"}

        doc_id1 = generate_document_id(content)
        doc_id2 = generate_document_id(content, metadata)

        # Different metadata should generate different IDs
        assert doc_id1 != doc_id2

    def test_chunk_text_basic(self):
        """Test basic text chunking."""
        text = "This is a test. " * 50  # Create longer text
        chunks = chunk_text(text, chunk_size=50, chunk_overlap=10)

        assert len(chunks) > 1
        assert all(len(chunk) <= 60 for chunk in chunks)  # Allow some flexibility

    def test_chunk_text_short(self):
        """Test chunking of short text."""
        text = "Short text"
        chunks = chunk_text(text, chunk_size=100)

        assert len(chunks) == 1
        assert chunks[0] == text

    def test_format_bytes(self):
        """Test byte formatting."""
        assert format_bytes(512) == "512.0 B"
        assert format_bytes(1024) == "1.0 KB"
        assert format_bytes(1024 * 1024) == "1.0 MB"
        assert format_bytes(1024 * 1024 * 1024) == "1.0 GB"

    def test_format_time(self):
        """Test time formatting."""
        assert format_time(30) == "30.0s"
        assert format_time(90) == "1.5m"
        assert format_time(3900) == "1.1h"

    def test_validate_file_extension(self):
        """Test file extension validation."""
        assert validate_file_extension(Path("test.py"), ["py", "txt"])
        assert validate_file_extension(Path("test.txt"), [".py", ".txt"])
        assert not validate_file_extension(Path("test.xyz"), ["py", "txt"])

    def test_clean_text(self):
        """Test text cleaning."""
        dirty_text = "  This   has   extra    spaces  \n\n  and  newlines  "
        cleaned = clean_text(dirty_text)

        assert cleaned == "This has extra spaces and newlines"

    def test_batch_items(self):
        """Test item batching."""
        items = list(range(10))
        batches = list(batch_items(items, 3))

        assert len(batches) == 4
        assert batches[0] == [0, 1, 2]
        assert batches[1] == [3, 4, 5]
        assert batches[2] == [6, 7, 8]
        assert batches[3] == [9]
