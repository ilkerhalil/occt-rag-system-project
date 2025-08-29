#!/usr/bin/env python3
"""
Sample script to demonstrate OCCT RAG system functionality.
This script shows how to use the implemented components.
"""

import logging
import tempfile
from pathlib import Path

from occt_rag.src.config.logging import setup_logging
from occt_rag.src.config.settings import OCCTRAGSettings
from occt_rag.src.data.discovery import DocumentDiscovery, FileFilter
from occt_rag.src.data.repository import OCCTRepository
from occt_rag.src.utils.helpers import format_bytes, format_time
from occt_rag.src.utils.progress import create_git_progress_callback, progress_tracker


def demo_configuration():
    """Demonstrate configuration system."""
    print("🔧 Configuration System Demo")
    print("=" * 50)

    # Load settings
    settings = OCCTRAGSettings()

    print(f"Project Root: {settings.project_root}")
    print(f"OCCT Repo Path: {settings.occt_repo_path}")
    print(f"Embedding Model: {settings.embedding_model}")
    print(f"Chunk Size: {settings.chunk_size}")
    print(f"Similarity Threshold: {settings.similarity_threshold}")
    print()


def demo_repository_management():
    """Demonstrate repository management."""
    print("📁 Repository Management Demo")
    print("=" * 50)

    # Use temporary directory for demo
    with tempfile.TemporaryDirectory() as temp_dir:
        repo_path = Path(temp_dir) / "OCCT_demo"

        repo = OCCTRepository(repo_path)

        print(f"Repository path: {repo_path}")
        print(f"Repository URL: {repo.REPO_URL}")
        print(f"Repository valid: {repo.is_repo_valid()}")

        # For demo purposes, we won't actually clone the large OCCT repo
        # Instead, create a mock repository structure
        create_mock_occt_structure(repo_path)

        print(f"Mock repository created")
        print(f"Repository valid: {repo.is_repo_valid()}")

        if repo.is_repo_valid():
            file_counts = repo.get_file_count()
            repo_size = repo.get_repository_size()

            print(f"Total files: {file_counts.get('total', 0)}")
            print(f"Header files: {file_counts.get('headers', 0)}")
            print(f"Source files: {file_counts.get('sources', 0)}")
            print(f"Documentation files: {file_counts.get('docs', 0)}")
            print(f"Repository size: {format_bytes(repo_size)}")

        print()


def demo_document_discovery():
    """Demonstrate document discovery."""
    print("🔍 Document Discovery Demo")
    print("=" * 50)

    with tempfile.TemporaryDirectory() as temp_dir:
        repo_path = Path(temp_dir) / "OCCT_demo"
        create_mock_occt_structure(repo_path)

        # Create file filter
        file_filter = FileFilter(
            include_patterns=["*.h", "*.cpp", "*.md", "*.rst"],
            exclude_patterns=["**/build/**", "**/CMakeFiles/**"],
            max_file_size=1024 * 1024,  # 1MB
            allowed_extensions={".h", ".hxx", ".cpp", ".md", ".rst", ".txt"},
            min_file_size=1
        )

        discovery = DocumentDiscovery(repo_path, file_filter)

        print(f"Discovering documents in: {repo_path}")

        # Discover documents
        discovered_files = list(discovery.discover_documents())

        print(f"Discovered {len(discovered_files)} files")

        # Show statistics
        stats = discovery.get_discovery_stats()
        print(f"Discovery stats: {stats}")

        # Show files by type
        files_by_type = discovery.get_files_by_type()
        for doc_type, files in files_by_type.items():
            print(f"{doc_type.value}: {len(files)} files")
            for file_path in files[:3]:  # Show first 3 files
                rel_path = file_path.relative_to(repo_path)
                print(f"  - {rel_path}")
            if len(files) > 3:
                print(f"  ... and {len(files) - 3} more")

        print()


def demo_progress_tracking():
    """Demonstrate progress tracking."""
    print("⏱️ Progress Tracking Demo")
    print("=" * 50)

    import time

    with progress_tracker(description="Demo Processing") as tracker:
        # Simulate a multi-step process
        task1 = tracker.start_task("files", 100, "Processing files")

        for i in range(100):
            time.sleep(0.01)  # Simulate work
            tracker.update_task(task1, advance=1)

            if i == 50:
                tracker.update_task(task1, description="Processing files (halfway)")

        elapsed = tracker.finish_task(task1, "Files processed successfully")
        print(f"Task completed in {elapsed:.2f}s")

    print()


def create_mock_occt_structure(repo_path: Path):
    """Create a mock OCCT repository structure for demo purposes."""
    repo_path.mkdir(parents=True, exist_ok=True)

    # Create OCCT characteristic directories and files
    directories = [
        "src/OpenGl",
        "src/gp",
        "src/TopoDS",
        "src/BRepAlgoAPI",
        "inc",
        "doc",
        "samples/qt",
        "samples/mfc",
        "tests/bugs",
        "tools/ShapeView"
    ]

    for dir_path in directories:
        (repo_path / dir_path).mkdir(parents=True, exist_ok=True)

    # Create sample files
    sample_files = [
        ("CMakeLists.txt", "# OCCT CMake configuration"),
        ("README.md", "# Open CASCADE Technology\n\nThis is a demo repository."),
        ("src/gp/gp_Pnt.hxx", "// Point class header\nclass gp_Pnt {};"),
        ("src/gp/gp_Pnt.cxx", "// Point class implementation\n#include <gp_Pnt.hxx>"),
        ("doc/overview.md", "# OCCT Overview\n\nThis document provides an overview."),
        ("samples/qt/sample.cpp", "// Qt sample application\n#include <QApplication>"),
        ("tests/bugs/bug12345.cpp", "// Test case for bug 12345"),
        ("tools/ShapeView/main.cpp", "// ShapeView tool main"),
    ]

    for file_path, content in sample_files:
        full_path = repo_path / file_path
        full_path.parent.mkdir(parents=True, exist_ok=True)
        full_path.write_text(content)


def main():
    """Run all demonstrations."""
    print("🚀 OCCT RAG System Demo")
    print("=" * 50)
    print("This demo shows the implemented functionality from Tasks 1-2")
    print()

    # Setup logging
    setup_logging(level="INFO")

    try:
        demo_configuration()
        demo_repository_management()
        demo_document_discovery()
        demo_progress_tracking()

        print("✅ All demos completed successfully!")
        print("\nNext steps:")
        print("- Task 3: Document Processing Pipeline")
        print("- Task 4: Vector Storage Implementation")
        print("- Task 5: Query Processing System")
        print("- Task 6: CLI and User Interface")

    except Exception as e:
        print(f"❌ Demo failed: {e}")
        logging.exception("Demo error")


if __name__ == "__main__":
    main()
