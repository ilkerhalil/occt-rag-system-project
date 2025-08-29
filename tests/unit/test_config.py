"""Tests for configuration module."""

from pathlib import Path

from occt_rag.src.config.settings import OCCTRAGSettings


class TestOCCTRAGSettings:
    """Test cases for OCCTRAGSettings."""

    def test_default_settings(self):
        """Test default settings initialization."""
        settings = OCCTRAGSettings()

        assert settings.embedding_model == "all-MiniLM-L6-v2"
        assert settings.llm_model == "llama3.1"
        assert settings.chunk_size == 1000
        assert settings.chunk_overlap == 200
        assert settings.default_k == 5
        assert settings.similarity_threshold == 0.7

    def test_custom_settings(self):
        """Test custom settings initialization."""
        settings = OCCTRAGSettings(
            chunk_size=500,
            chunk_overlap=100,
            embedding_model="custom-model",
        )

        assert settings.chunk_size == 500
        assert settings.chunk_overlap == 100
        assert settings.embedding_model == "custom-model"

    def test_path_settings(self):
        """Test path settings."""
        custom_root = Path("/custom/root")
        settings = OCCTRAGSettings(project_root=custom_root)

        assert settings.project_root == custom_root
        assert isinstance(settings.occt_repo_path, Path)
        assert isinstance(settings.vector_db_path, Path)
        assert isinstance(settings.cache_dir, Path)
