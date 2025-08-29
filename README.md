# OCCT RAG System

A local Retrieval-Augmented Generation (RAG) system for Open CASCADE Technology (OCCT) documentation and code.

## Overview

The OCCT RAG System enables intelligent querying of OCCT documentation, examples, and source code using advanced AI techniques. It combines vector similarity search with large language models to provide accurate, context-aware answers about OCCT development.

## Features

- **Local RAG System**: Runs entirely on your machine for privacy and security
- **OCCT Integration**: Specialized for Open CASCADE Technology documentation and code
- **Multiple Document Types**: Supports documentation, examples, headers, source files
- **Intelligent Chunking**: Smart text splitting with overlap for better context
- **Vector Search**: Fast similarity search using ChromaDB
- **LLM Integration**: Uses Ollama for local language model inference
- **Extensible Architecture**: Modular design for easy customization and extension

## Tech Stack

- **Python 3.11+**: Modern Python with type hints
- **ChromaDB**: Vector database for embeddings storage
- **Ollama**: Local LLM inference engine
- **Sentence Transformers**: For generating text embeddings
- **Pydantic**: Data validation and settings management
- **Rich**: Beautiful terminal output and progress tracking
- **GitPython**: Repository management and updates

## Installation

### Prerequisites

1. **Python 3.11+** installed on your system
2. **Ollama** installed and running locally
3. **Git** for repository management

### Install Ollama

Visit [ollama.ai](https://ollama.ai) and follow installation instructions for your platform.

Start Ollama and pull a model:
```bash
ollama serve
ollama pull llama3.1
```

### Install OCCT RAG System

1. Clone this repository:
```bash
git clone <repository-url>
cd occt-rag-system-project
```

2. Create and activate a virtual environment:
```bash
conda create -n occt-rag-system python=3.11
conda activate occt-rag-system
```

3. Install the package:
```bash
pip install -e .
```

4. Install development dependencies (optional):
```bash
pip install -e ".[dev]"
```

5. Set up pre-commit hooks (optional):
```bash
pre-commit install
```

## Quick Start

### Command Line Interface (CLI)

The easiest way to use OCCT RAG System is through the command line interface:

```bash
# Show available commands
occt-rag --help

# Show current configuration
occt-rag config

# Set up OCCT repository (first time only)
occt-rag setup ./OCCT

# Discover and analyze documents
occt-rag discover ./OCCT

# Show repository information
occt-rag info ./OCCT

# Update repository to latest version
occt-rag update ./OCCT

# Run interactive demo
occt-rag demo ./OCCT
```

**Note:** If you get a "command not found" error, you can use the module directly:
```bash
python -m occt_rag.cli --help
```

Or create an alias in your shell:
```bash
echo 'alias occt-rag="python -m occt_rag.cli"' >> ~/.bashrc  # or ~/.zshrc
source ~/.bashrc  # or ~/.zshrc
```

### Python API Usage

You can also use the system programmatically:

1. **Initialize the system**:
```python
from occt_rag import OCCTRAGSettings
from occt_rag.src.config.logging import setup_logging

# Setup logging
setup_logging(level="INFO")

# Load configuration
settings = OCCTRAGSettings()
```

2. **Clone OCCT repository** (first time only):
```python
from occt_rag.src.data.repository import OCCTRepository

repo = OCCTRepository(settings.occt_repo_path)
repo.clone_or_update()
```

3. **Process documents and build vector database**:
```python
# This will be implemented in Task 2 and 3
# Example usage will be added
```

4. **Query the system**:
```python
# This will be implemented in later tasks
# Example usage will be added
```

## Configuration

The system uses environment variables and configuration files for customization:

### Environment Variables

Create a `.env` file in the project root:

```bash
# Paths
OCCT_RAG_PROJECT_ROOT=/path/to/project
OCCT_RAG_OCCT_REPO_PATH=/path/to/OCCT
OCCT_RAG_VECTOR_DB_PATH=/path/to/chroma_db
OCCT_RAG_CACHE_DIR=/path/to/cache

# Models
OCCT_RAG_EMBEDDING_MODEL=all-MiniLM-L6-v2
OCCT_RAG_LLM_MODEL=llama3.1
OCCT_RAG_OLLAMA_BASE_URL=http://localhost:11434

# Processing
OCCT_RAG_CHUNK_SIZE=1000
OCCT_RAG_CHUNK_OVERLAP=200
OCCT_RAG_BATCH_SIZE=32

# Query settings
OCCT_RAG_MAX_CONTEXT_LENGTH=4000
OCCT_RAG_DEFAULT_K=5
OCCT_RAG_SIMILARITY_THRESHOLD=0.7

# Logging
OCCT_RAG_LOG_LEVEL=INFO
OCCT_RAG_LOG_FILE=occt_rag.log
```

### Programmatic Configuration

```python
from occt_rag import OCCTRAGSettings

settings = OCCTRAGSettings(
    chunk_size=500,
    embedding_model="custom-model",
    log_level="DEBUG"
)
```

## Development

### Project Structure

```
occt_rag/
├── src/
│   ├── config/          # Configuration and settings
│   ├── core/            # Base classes and interfaces
│   ├── data/            # Data models and repository management
│   └── utils/           # Utility functions
├── tests/
│   ├── unit/            # Unit tests
│   └── conftest.py      # Test configuration
├── docs/               # Documentation
├── requirements.txt    # Production dependencies
├── requirements-dev.txt # Development dependencies
└── pyproject.toml      # Project configuration
```

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=occt_rag

# Run specific test file
pytest tests/unit/test_base.py

# Run with verbose output
pytest -v
```

### Code Quality

The project uses several tools for code quality:

```bash
# Format code
black occt_rag/

# Sort imports
isort occt_rag/

# Lint code
pylint occt_rag/

# Type checking
mypy occt_rag/

# Run all checks
pre-commit run --all-files
```

### Adding New Features

1. Create feature branch: `git checkout -b feature/new-feature`
2. Implement feature with tests
3. Ensure all tests pass: `pytest`
4. Ensure code quality: `pre-commit run --all-files`
5. Update documentation
6. Submit pull request

## Architecture

### Core Components

- **Document**: Base model for all documents in the system
- **DocumentLoader**: Abstract interface for loading documents from various sources
- **DocumentProcessor**: Abstract interface for processing and transforming documents
- **VectorStore**: Abstract interface for vector storage and similarity search
- **EmbeddingModel**: Abstract interface for generating text embeddings
- **RAGSystem**: Abstract interface for complete RAG functionality

### Design Principles

- **Modularity**: Each component has a single responsibility
- **Extensibility**: Easy to add new document types, processing methods, or models
- **Type Safety**: Full type hints for better development experience
- **Error Handling**: Comprehensive error handling with custom exceptions
- **Testing**: High test coverage with unit and integration tests
- **Documentation**: Clear documentation for all public APIs

## Roadmap

### Completed
- ✅ Project foundation and structure
- ✅ Configuration system
- ✅ Base classes and interfaces
- ✅ Logging infrastructure
- ✅ Development tooling

### In Progress
- 🚧 Repository management (Task 2)
- 🚧 Document processing pipeline (Task 3)

### Planned
- 📋 Vector database integration
- 📋 Embedding generation
- 📋 Query processing
- 📋 CLI interface
- 📋 Web interface

## Contributing

We welcome contributions! Please see our contributing guidelines:

1. Fork the repository
2. Create a feature branch
3. Make your changes with tests
4. Ensure all checks pass
5. Submit a pull request

### Development Setup

```bash
# Clone your fork
git clone <your-fork-url>
cd occt-rag-system-project

# Create development environment
conda create -n occt-rag-dev python=3.11
conda activate occt-rag-dev

# Install with development dependencies
pip install -e ".[dev]"

# Set up pre-commit hooks
pre-commit install
```

## License

This project is licensed under the MIT License. See LICENSE file for details.

## Support

- **Issues**: Report bugs and request features via GitHub Issues
- **Discussions**: Join community discussions in GitHub Discussions
- **Documentation**: See docs/ directory for detailed documentation

## Acknowledgments

- Open CASCADE Technology team for the excellent CAD kernel
- ChromaDB team for the vector database
- Ollama team for local LLM inference
- The open-source community for the amazing tools and libraries

---

**Note**: This is an active development project. APIs may change between versions. Please check the changelog before upgrading.
