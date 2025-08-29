"""Document discovery and analysis for OCCT repository."""

import logging
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Dict, Generator, List, Optional, Set

from occt_rag.src.data.models import DocumentType, FileInfo
from occt_rag.src.utils.helpers import get_file_size, validate_file_extension

logger = logging.getLogger(__name__)


@dataclass
class FileFilter:
    """Configuration for filtering files during discovery."""

    include_patterns: List[str]
    exclude_patterns: List[str]
    max_file_size: int  # in bytes
    allowed_extensions: Set[str]
    min_file_size: int = 0  # minimum file size in bytes


class DocumentDiscovery:
    """Discovers and categorizes documents in OCCT repository."""

    # OCCT-specific paths with priority ordering
    PRIORITY_PATHS = [
        "doc/**/*",  # Documentation files
        "samples/**/*",  # Examples and samples
        "tests/**/*",  # Test examples
        "tools/**/*",  # Tool examples
        "src/**/*.h",  # Headers only from src
        "src/**/*.hxx",  # Headers only from src
        "*.md",  # Root markdown files
        "*.rst",  # Root reStructuredText files
        "*.txt",  # Root text files
        "README*",  # README files
        "INSTALL*",  # Installation docs
        "CHANGELOG*",  # Change logs
    ]

    # Patterns to skip
    SKIP_PATTERNS = [
        "**/CMakeFiles/**",
        "CMakeFiles/**",
        "**/build/**",
        "build/**",
        "**/Build/**",
        "Build/**",
        "**/.git/**",
        ".git/**",
        "**/generated/**",
        "generated/**",
        "**/Generated/**",
        "Generated/**",
        "**/__pycache__/**",
        "__pycache__/**",
        "**/node_modules/**",
        "node_modules/**",
        "**/bin/**",
        "bin/**",
        "**/obj/**",
        "obj/**",
        "**/Debug/**",
        "Debug/**",
        "**/Release/**",
        "Release/**",
        "**/*.o",
        "**/*.obj",
        "**/*.exe",
        "**/*.dll",
        "**/*.so",
        "**/*.dylib",
        "**/*.a",
        "**/*.lib",
        "**/.*",  # Hidden files
    ]

    # File extension mapping to document types
    EXTENSION_MAPPING = {
        # Documentation
        ".md": DocumentType.DOCUMENTATION,
        ".rst": DocumentType.DOCUMENTATION,
        ".txt": DocumentType.DOCUMENTATION,
        ".dox": DocumentType.DOCUMENTATION,
        ".doxy": DocumentType.DOCUMENTATION,
        # Headers
        ".h": DocumentType.HEADER,
        ".hxx": DocumentType.HEADER,
        ".hpp": DocumentType.HEADER,
        ".hh": DocumentType.HEADER,
        # Source files (selective inclusion)
        ".cpp": DocumentType.SOURCE,
        ".cxx": DocumentType.SOURCE,
        ".cc": DocumentType.SOURCE,
        ".c": DocumentType.SOURCE,
    }

    def __init__(self, repo_path: Path, file_filter: FileFilter):
        """Initialize document discovery.

        Args:
            repo_path: Path to OCCT repository
            file_filter: File filtering configuration
        """
        self.repo_path = Path(repo_path)
        self.file_filter = file_filter
        self._stats = defaultdict(int)

    def discover_documents(self) -> Generator[Path, None, None]:
        """Discover all relevant documents in the repository.

        Yields:
            File paths that match the discovery criteria
        """
        logger.info(f"Starting document discovery in {self.repo_path}")

        if not self.repo_path.exists():
            logger.error(f"Repository path does not exist: {self.repo_path}")
            return

        # Reset stats
        self._stats.clear()

        # Discover files using priority patterns
        discovered_files = set()

        for pattern in self.PRIORITY_PATHS:
            pattern_files = self._discover_by_pattern(pattern)
            for file_path in pattern_files:
                if file_path not in discovered_files:
                    discovered_files.add(file_path)
                    if self.should_process_file(file_path):
                        self._stats["processed"] += 1
                        yield file_path
                    else:
                        self._stats["skipped"] += 1

        logger.info(
            f"Discovery complete. Processed: {self._stats['processed']}, "
            f"Skipped: {self._stats['skipped']}"
        )

    def _discover_by_pattern(self, pattern: str) -> Generator[Path, None, None]:
        """Discover files matching a specific pattern.

        Args:
            pattern: Glob pattern to match

        Yields:
            File paths matching the pattern
        """
        try:
            for file_path in self.repo_path.glob(pattern):
                if file_path.is_file():
                    self._stats["total"] += 1
                    yield file_path
        except Exception as e:
            logger.warning(f"Error processing pattern '{pattern}': {e}")

    def categorize_file(self, file_path: Path) -> DocumentType:
        """Categorize a file based on its path and extension.

        Args:
            file_path: Path to the file

        Returns:
            Document type classification
        """
        file_path = Path(file_path)
        path_str = str(file_path).lower()

        # Check by path patterns first (more specific for special files)
        if any(pattern in path_str for pattern in ["readme", "install", "changelog"]):
            return DocumentType.README

        if any(pattern in path_str for pattern in ["sample", "example", "demo"]):
            return DocumentType.EXAMPLE

        if any(pattern in path_str for pattern in ["test", "tests"]):
            return DocumentType.TEST

        if any(pattern in path_str for pattern in ["tutorial/", "guide/"]):
            return DocumentType.TUTORIAL

        if any(pattern in path_str for pattern in ["reference", "ref", "api"]):
            return DocumentType.REFERENCE

        if any(pattern in path_str for pattern in ["doc/", "docs/", "documentation/"]):
            return DocumentType.DOCUMENTATION

        # Check by file extension
        extension = file_path.suffix.lower()
        if extension in self.EXTENSION_MAPPING:
            return self.EXTENSION_MAPPING[extension]

        # Default fallback
        if extension in [".md", ".rst", ".txt"]:
            return DocumentType.DOCUMENTATION

        return DocumentType.SOURCE

    def should_process_file(self, file_path: Path) -> bool:
        """Determine if a file should be processed based on filters.

        Args:
            file_path: Path to the file

        Returns:
            True if file should be processed
        """
        file_path = Path(file_path)

        # Check if file exists
        if not file_path.exists():
            return False

        # Convert to relative path for pattern matching
        try:
            rel_path = file_path.relative_to(self.repo_path)
        except ValueError:
            # File is not within repo path
            return False

        # Check exclude patterns first
        for pattern in self.SKIP_PATTERNS + self.file_filter.exclude_patterns:
            if rel_path.match(pattern):
                return False

        # Check include patterns
        include_match = False
        for pattern in self.file_filter.include_patterns:
            if rel_path.match(pattern):
                include_match = True
                break

        # If include patterns are specified but no match found, skip
        if self.file_filter.include_patterns and not include_match:
            return False

        # Check file extension
        if not validate_file_extension(
            file_path, list(self.file_filter.allowed_extensions)
        ):
            return False

        # Check file size
        file_size = get_file_size(file_path)
        if (
            file_size < self.file_filter.min_file_size
            or file_size > self.file_filter.max_file_size
        ):
            return False

        return True

    def get_discovery_stats(self) -> Dict[str, int]:
        """Get statistics from the last discovery run.

        Returns:
            Dictionary with discovery statistics
        """
        return dict(self._stats)

    def create_file_info(self, file_path: Path) -> FileInfo:
        """Create FileInfo object for a discovered file.

        Args:
            file_path: Path to the file

        Returns:
            FileInfo object with file metadata
        """
        file_path = Path(file_path)
        stat = file_path.stat()

        return FileInfo(
            path=file_path,
            size=stat.st_size,
            modified_time=datetime.fromtimestamp(stat.st_mtime),
            document_type=self.categorize_file(file_path),
            encoding=self._detect_encoding(file_path),
        )

    def _detect_encoding(self, file_path: Path) -> Optional[str]:
        """Detect file encoding.

        Args:
            file_path: Path to the file

        Returns:
            Detected encoding or None
        """
        try:
            import chardet

            with open(file_path, "rb") as f:
                raw_data = f.read(8192)  # Read first 8KB
                result = chardet.detect(raw_data)
                return result.get("encoding") if result else "utf-8"

        except ImportError:
            # chardet not available, return default
            return "utf-8"
        except Exception:
            return None

    def get_files_by_type(self) -> Dict[DocumentType, List[Path]]:
        """Get all discovered files grouped by document type.

        Returns:
            Dictionary mapping document types to file lists
        """
        files_by_type = defaultdict(list)

        for file_path in self.discover_documents():
            doc_type = self.categorize_file(file_path)
            files_by_type[doc_type].append(file_path)

        return dict(files_by_type)

    def estimate_processing_time(self) -> float:
        """Estimate processing time based on discovered files.

        Returns:
            Estimated processing time in seconds
        """
        total_files = self._stats.get("processed", 0)

        # Rough estimate: 0.1 seconds per file for processing
        # This can be adjusted based on actual performance metrics
        estimated_time = total_files * 0.1

        return estimated_time
