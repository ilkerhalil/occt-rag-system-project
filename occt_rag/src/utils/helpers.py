"""Utility helper functions for OCCT RAG system."""

import hashlib
import os
import time
from pathlib import Path
from typing import Any, Dict, Generator, List, Optional, Union


def generate_document_id(content: str, metadata: Dict[str, Any] = None) -> str:
    """Generate a unique document ID based on content and metadata.

    Args:
        content: Document content
        metadata: Document metadata

    Returns:
        Unique document ID
    """
    data = content
    if metadata:
        # Sort metadata keys for consistent hashing
        metadata_str = str(sorted(metadata.items()))
        data += metadata_str

    return hashlib.sha256(data.encode()).hexdigest()[:16]


def chunk_text(
    text: str,
    chunk_size: int = 1000,
    chunk_overlap: int = 200,
    separators: Optional[List[str]] = None,
) -> List[str]:
    """Split text into overlapping chunks.

    Args:
        text: Text to chunk
        chunk_size: Maximum chunk size
        chunk_overlap: Overlap between chunks
        separators: List of separators to use for splitting

    Returns:
        List of text chunks
    """
    if separators is None:
        separators = ["\n\n", "\n", ".", "!", "?", ";", " "]

    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size

        if end >= len(text):
            chunks.append(text[start:])
            break

        # Try to find a good breaking point
        best_end = end
        for separator in separators:
            sep_pos = text.rfind(separator, start, end)
            if sep_pos > start:
                best_end = sep_pos + len(separator)
                break

        chunks.append(text[start:best_end])
        start = best_end - chunk_overlap

        # Ensure we don't go backwards
        if start <= chunks[-1].find(text[start : start + 10]):
            start = best_end

    return [chunk.strip() for chunk in chunks if chunk.strip()]


def safe_file_read(file_path: Path, encoding: str = "utf-8") -> Optional[str]:
    """Safely read a file with fallback encodings.

    Args:
        file_path: Path to the file
        encoding: Primary encoding to try

    Returns:
        File content or None if reading fails
    """
    encodings = [encoding, "utf-8", "latin-1", "ascii"]

    for enc in encodings:
        try:
            with open(file_path, "r", encoding=enc) as f:
                return f.read()
        except (UnicodeDecodeError, UnicodeError):
            continue
        except Exception:
            return None

    return None


def get_file_size(file_path: Path) -> int:
    """Get file size in bytes.

    Args:
        file_path: Path to the file

    Returns:
        File size in bytes
    """
    try:
        return file_path.stat().st_size
    except Exception:
        return 0


def format_bytes(size: int) -> str:
    """Format byte size in human readable format.

    Args:
        size: Size in bytes

    Returns:
        Formatted size string
    """
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if size < 1024.0:
            return f"{size:.1f} {unit}"
        size /= 1024.0
    return f"{size:.1f} PB"


def format_time(seconds: float) -> str:
    """Format time in human readable format.

    Args:
        seconds: Time in seconds

    Returns:
        Formatted time string
    """
    if seconds < 60:
        return f"{seconds:.1f}s"
    elif seconds < 3600:
        minutes = seconds / 60
        return f"{minutes:.1f}m"
    else:
        hours = seconds / 3600
        return f"{hours:.1f}h"


def create_directory(path: Union[str, Path], exist_ok: bool = True) -> Path:
    """Create directory with error handling.

    Args:
        path: Directory path
        exist_ok: Don't raise error if directory exists

    Returns:
        Created directory path

    Raises:
        OSError: If directory creation fails
    """
    path = Path(path)
    path.mkdir(parents=True, exist_ok=exist_ok)
    return path


def batch_items(items: List[Any], batch_size: int) -> Generator[List[Any], None, None]:
    """Yield batches of items.

    Args:
        items: List of items to batch
        batch_size: Size of each batch

    Yields:
        Batches of items
    """
    for i in range(0, len(items), batch_size):
        yield items[i : i + batch_size]


def timer() -> float:
    """Get current timestamp for timing operations.

    Returns:
        Current timestamp
    """
    return time.perf_counter()


def validate_file_extension(file_path: Path, allowed_extensions: List[str]) -> bool:
    """Validate if file has an allowed extension.

    Args:
        file_path: Path to the file
        allowed_extensions: List of allowed extensions (with or without dots)

    Returns:
        True if extension is allowed
    """
    file_ext = file_path.suffix.lower()
    allowed_exts = [
        ext if ext.startswith(".") else f".{ext}" for ext in allowed_extensions
    ]
    return file_ext in allowed_exts


def clean_text(text: str) -> str:
    """Clean and normalize text content.

    Args:
        text: Text to clean

    Returns:
        Cleaned text
    """
    # Remove excessive whitespace
    text = " ".join(text.split())

    # Remove control characters
    text = "".join(char for char in text if ord(char) >= 32 or char in ["\n", "\t"])

    return text.strip()


def get_environment_info() -> Dict[str, str]:
    """Get environment information for debugging.

    Returns:
        Dictionary with environment info
    """
    return {
        "python_version": os.sys.version,
        "platform": os.name,
        "cwd": str(Path.cwd()),
        "user": os.environ.get("USER", "unknown"),
        "home": str(Path.home()),
    }
