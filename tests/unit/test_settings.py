"""Unit tests for configuration settings."""

from pathlib import Path

from occt_rag.src.config.settings import OCCTRAGSettings


class TestOCCTRAGSettings:
    """Test cases for OCCT RAG settings."""

    def test_default_settings(self):
        """Test default settings values."""
        settings = OCCTRAGSettings()

        assert settings.project_root == Path.cwd()
        assert settings.occt_repo_path == Path("./OCCT")
        assert settings.vector_db_path == Path("./occt_chroma_db")
        assert settings.cache_dir == Path("./cache")

        assert settings.embedding_model == "all-MiniLM-L6-v2"
        assert settings.llm_model == "llama3.1"
        assert settings.ollama_base_url == "http://localhost:11434"

        assert settings.chunk_size == 1000
        assert settings.chunk_overlap == 200
        assert settings.batch_size == 32

        assert settings.max_context_length == 4000
        assert settings.default_k == 5
        assert settings.similarity_threshold == 0.7

    def test_custom_settings(self):
        """Test settings with custom values."""
        custom_root = Path("/custom/path")

        settings = OCCTRAGSettings(
            project_root=custom_root,
            chunk_size=500,
            batch_size=16,
            similarity_threshold=0.8,
        )

        assert settings.project_root == custom_root
        assert settings.chunk_size == 500
        assert settings.batch_size == 16
        assert settings.similarity_threshold == 0.8

    def test_environment_prefix(self):
        """Test that environment prefix is set correctly."""
        # This test would need environment variables to be set
        # For now, just verify the config class has the right prefix
        assert OCCTRAGSettings.Config.env_prefix == "OCCT_RAG_"

    def test_env_file_config(self):
        """Test that env file is configured correctly."""
        assert OCCTRAGSettings.Config.env_file == ".env"
