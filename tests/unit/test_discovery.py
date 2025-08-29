"""Tests for document discovery functionality."""

from pathlib import Path
from unittest.mock import patch

import pytest
from occt_rag.src.data.discovery import DocumentDiscovery, FileFilter
from occt_rag.src.data.models import DocumentType


class TestFileFilter:
    """Test cases for FileFilter dataclass."""

    def test_file_filter_creation(self):
        """Test FileFilter creation with all parameters."""
        filter_config = FileFilter(
            include_patterns=["*.cpp", "*.h"],
            exclude_patterns=["**/build/**"],
            max_file_size=1024 * 1024,  # 1MB
            allowed_extensions={".cpp", ".h", ".md"},
            min_file_size=10,
        )

        assert filter_config.include_patterns == ["*.cpp", "*.h"]
        assert filter_config.exclude_patterns == ["**/build/**"]
        assert filter_config.max_file_size == 1024 * 1024
        assert filter_config.allowed_extensions == {".cpp", ".h", ".md"}
        assert filter_config.min_file_size == 10


class TestDocumentDiscovery:
    """Test cases for DocumentDiscovery class."""

    @pytest.fixture
    def file_filter(self):
        """Create a test file filter."""
        return FileFilter(
            include_patterns=["*.cpp", "*.h", "*.md"],
            exclude_patterns=["**/build/**", "**/CMakeFiles/**"],
            max_file_size=1024 * 1024,  # 1MB
            allowed_extensions={".cpp", ".h", ".md", ".txt", ".rst"},
            min_file_size=1,
        )

    @pytest.fixture
    def discovery(self, temp_dir, file_filter):
        """Create a DocumentDiscovery instance."""
        return DocumentDiscovery(temp_dir, file_filter)

    def test_init(self, temp_dir, file_filter):
        """Test DocumentDiscovery initialization."""
        discovery = DocumentDiscovery(temp_dir, file_filter)

        assert discovery.repo_path == temp_dir
        assert discovery.file_filter == file_filter
        assert len(discovery._stats) == 0

    def test_categorize_file_by_path(self, discovery):
        """Test file categorization by path patterns."""
        test_cases = [
            ("README.md", DocumentType.README),
            ("doc/user_guide.md", DocumentType.DOCUMENTATION),
            ("samples/example.cpp", DocumentType.EXAMPLE),
            ("tests/test_main.cpp", DocumentType.TEST),
            ("src/header.h", DocumentType.HEADER),
            ("src/source.cpp", DocumentType.SOURCE),
            ("tutorial/getting_started.md", DocumentType.TUTORIAL),
            ("reference/api.rst", DocumentType.REFERENCE),
        ]

        for file_path, expected_type in test_cases:
            result = discovery.categorize_file(Path(file_path))
            assert result == expected_type, f"Failed for {file_path}"

    def test_categorize_file_by_extension(self, discovery):
        """Test file categorization by extension."""
        test_cases = [
            ("file.h", DocumentType.HEADER),
            ("file.hxx", DocumentType.HEADER),
            ("file.cpp", DocumentType.SOURCE),
            ("file.md", DocumentType.DOCUMENTATION),
            ("file.rst", DocumentType.DOCUMENTATION),
            ("file.txt", DocumentType.DOCUMENTATION),
        ]

        for file_path, expected_type in test_cases:
            result = discovery.categorize_file(Path(file_path))
            assert result == expected_type, f"Failed for {file_path}"

    def test_should_process_file_exclude_patterns(self, discovery, temp_dir):
        """Test file filtering with exclude patterns."""
        # Create test files
        test_files = [
            temp_dir / "good_file.cpp",
            temp_dir / "build" / "bad_file.cpp",
            temp_dir / "CMakeFiles" / "bad_file.cpp",
            temp_dir / "src" / "good_file.h",
        ]

        for file_path in test_files:
            file_path.parent.mkdir(parents=True, exist_ok=True)
            file_path.write_text("test content")

        # Test filtering
        assert discovery.should_process_file(test_files[0])  # good_file.cpp
        assert not discovery.should_process_file(test_files[1])  # build/bad_file.cpp
        assert not discovery.should_process_file(
            test_files[2]
        )  # CMakeFiles/bad_file.cpp
        assert discovery.should_process_file(test_files[3])  # src/good_file.h

    def test_should_process_file_extension_filter(self, discovery, temp_dir):
        """Test file filtering by extension."""
        # Create test files
        good_file = temp_dir / "test.cpp"
        bad_file = temp_dir / "test.exe"

        good_file.write_text("test content")
        bad_file.write_text("test content")

        assert discovery.should_process_file(good_file)
        assert not discovery.should_process_file(bad_file)

    def test_should_process_file_size_filter(self, discovery, temp_dir):
        """Test file filtering by size."""
        # Create files of different sizes
        small_file = temp_dir / "small.cpp"
        large_file = temp_dir / "large.cpp"

        small_file.write_text("")  # Empty file
        large_file.write_text("x" * (2 * 1024 * 1024))  # 2MB file

        # Small file should be rejected (below min_file_size of 1)
        assert not discovery.should_process_file(small_file)

        # Large file should be rejected (above max_file_size of 1MB)
        assert not discovery.should_process_file(large_file)

    def test_discover_documents_empty_repo(self, discovery):
        """Test document discovery in empty repository."""
        documents = list(discovery.discover_documents())
        assert len(documents) == 0

    def test_discover_documents_with_files(self, discovery, temp_dir):
        """Test document discovery with actual files."""
        # Create test repository structure matching PRIORITY_PATHS
        files_to_create = [
            "README.md",  # Root markdown - matches *.md
            "doc/guide.md",  # Documentation - matches doc/**
            "samples/example.cpp",  # Samples - matches samples/**
            "src/header.h",  # Header - matches src/**/*.h
            "src/source.cpp",  # Source - not in priority paths
            "build/ignored.cpp",  # Should be ignored
        ]

        for file_path in files_to_create:
            full_path = temp_dir / file_path
            full_path.parent.mkdir(parents=True, exist_ok=True)
            full_path.write_text(f"Content of {file_path}")

        documents = list(discovery.discover_documents())

        # Should find files that match PRIORITY_PATHS except build/
        # Expected: README.md, doc/guide.md, samples/example.cpp, src/header.h
        assert len(documents) >= 4

        # Check that build directory files are excluded
        discovered_paths = [str(d) for d in documents]
        assert not any("build" in path for path in discovered_paths)

    def test_get_discovery_stats(self, discovery, temp_dir):
        """Test getting discovery statistics."""
        # Create some test files
        test_file = temp_dir / "test.cpp"
        test_file.write_text("test content")

        # Run discovery
        list(discovery.discover_documents())

        stats = discovery.get_discovery_stats()
        assert isinstance(stats, dict)
        assert "total" in stats or "processed" in stats or "skipped" in stats

    def test_get_files_by_type(self, discovery, temp_dir):
        """Test getting files grouped by type."""
        # Create test files of different types
        files_to_create = [
            ("README.md", DocumentType.README),
            ("doc/guide.md", DocumentType.DOCUMENTATION),
            ("samples/example.cpp", DocumentType.EXAMPLE),
            ("src/header.h", DocumentType.HEADER),
        ]

        for file_path, _ in files_to_create:
            full_path = temp_dir / file_path
            full_path.parent.mkdir(parents=True, exist_ok=True)
            full_path.write_text(f"Content of {file_path}")

        files_by_type = discovery.get_files_by_type()

        assert isinstance(files_by_type, dict)
        # Should have at least some document types
        assert len(files_by_type) >= 1

    def test_estimate_processing_time(self, discovery):
        """Test processing time estimation."""
        # Mock some stats
        discovery._stats["processed"] = 100

        estimated_time = discovery.estimate_processing_time()

        assert estimated_time > 0
        assert estimated_time == 100 * 0.1  # 0.1 seconds per file

    @patch("chardet.detect")
    def test_detect_encoding_with_chardet(self, mock_detect, discovery, temp_dir):
        """Test encoding detection with chardet available."""
        test_file = temp_dir / "test.txt"
        test_file.write_text("test content", encoding="utf-8")

        mock_detect.return_value = {"encoding": "utf-8"}

        encoding = discovery._detect_encoding(test_file)
        assert encoding == "utf-8"

    def test_detect_encoding_without_chardet(self, discovery, temp_dir):
        """Test encoding detection without chardet."""
        test_file = temp_dir / "test.txt"
        test_file.write_text("test content")

        # This will use the fallback since chardet import will fail in test env
        with patch("builtins.__import__", side_effect=ImportError):
            encoding = discovery._detect_encoding(test_file)
            assert encoding == "utf-8"
