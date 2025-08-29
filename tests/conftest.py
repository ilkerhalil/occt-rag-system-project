"""Pytest configuration and fixtures for OCCT RAG system tests."""

import tempfile
from pathlib import Path
from typing import Generator

import pytest
from occt_rag.src.config.settings import OCCTRAGSettings
from occt_rag.src.core.base import Document
from occt_rag.src.data.models import DocumentMetadata, DocumentType


@pytest.fixture
def temp_dir() -> Generator[Path, None, None]:
    """Create a temporary directory for tests.

    Yields:
        Temporary directory path
    """
    with tempfile.TemporaryDirectory() as tmp_dir:
        yield Path(tmp_dir)


@pytest.fixture
def test_settings(temp_dir: Path) -> OCCTRAGSettings:
    """Create test settings with temporary paths.

    Args:
        temp_dir: Temporary directory

    Returns:
        Test settings instance
    """
    return OCCTRAGSettings(
        project_root=temp_dir,
        occt_repo_path=temp_dir / "OCCT",
        vector_db_path=temp_dir / "occt_chroma_db",
        cache_dir=temp_dir / "cache",
        chunk_size=100,  # Smaller for testing
        batch_size=2,  # Smaller for testing
    )


@pytest.fixture
def sample_document() -> Document:
    """Create a sample document for testing.

    Returns:
        Sample document
    """
    metadata = DocumentMetadata(
        document_type=DocumentType.DOCUMENTATION,
        language="cpp",
        tags=["test", "sample"],
    )

    return Document(
        content="This is a sample document for testing purposes.",
        metadata=metadata.dict(),
        id="test_doc_001",
    )


@pytest.fixture
def sample_documents() -> list[Document]:
    """Create multiple sample documents for testing.

    Returns:
        List of sample documents
    """
    documents = []
    for i in range(5):
        metadata = DocumentMetadata(
            document_type=DocumentType.DOCUMENTATION,
            language="cpp",
            tags=["test", f"sample_{i}"],
        )

        documents.append(
            Document(
                content=f"This is sample document number {i} for testing.",
                metadata=metadata.dict(),
                id=f"test_doc_{i:03d}",
            )
        )

    return documents


@pytest.fixture
def sample_text_file(temp_dir: Path) -> Path:
    """Create a sample text file for testing.

    Args:
        temp_dir: Temporary directory

    Returns:
        Path to sample text file
    """
    file_path = temp_dir / "sample.txt"
    content = """# Sample Document

This is a sample document with some content.

## Section 1
This section contains some information about OCCT.

## Section 2
This section contains code examples:

```cpp
#include <Standard.hxx>
Standard_Real value = 1.0;
```

## Conclusion
This concludes the sample document.
"""
    file_path.write_text(content)
    return file_path


@pytest.fixture
def sample_cpp_file(temp_dir: Path) -> Path:
    """Create a sample C++ file for testing.

    Args:
        temp_dir: Temporary directory

    Returns:
        Path to sample C++ file
    """
    file_path = temp_dir / "sample.hxx"
    content = """// Sample OCCT header file
#ifndef _Sample_HeaderFile
#define _Sample_HeaderFile

#include <Standard.hxx>
#include <Standard_DefineAlloc.hxx>

//! Sample class for testing
class Sample_Class
{
public:
  DEFINE_STANDARD_ALLOC

  //! Default constructor
  Sample_Class();

  //! Destructor
  virtual ~Sample_Class();

  //! Get value
  Standard_Real GetValue() const { return myValue; }

  //! Set value
  void SetValue(const Standard_Real theValue) { myValue = theValue; }

private:
  Standard_Real myValue; //!< Sample value
};

#endif // _Sample_HeaderFile
"""
    file_path.write_text(content)
    return file_path
