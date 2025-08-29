"""Base classes and interfaces for OCCT RAG system."""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class Document(BaseModel):
    """Base document model for the RAG system.

    Represents a document with content, metadata, and optional embedding.
    """

    content: str = Field(..., description="Document content")
    metadata: Dict[str, Any] = Field(
        default_factory=dict, description="Document metadata"
    )
    embedding: Optional[List[float]] = Field(
        None, description="Document embedding vector"
    )
    id: Optional[str] = Field(None, description="Unique document identifier")

    class Config:
        """Pydantic configuration."""

        arbitrary_types_allowed = True


class DocumentLoader(ABC):
    """Abstract base class for document loaders.

    Document loaders are responsible for loading documents from various sources
    such as files, repositories, databases, etc.
    """

    @abstractmethod
    def load_documents(self) -> List[Document]:
        """Load documents from the source.

        Returns:
            List of loaded documents

        Raises:
            NotImplementedError: If not implemented by subclass
        """
        raise NotImplementedError("Subclasses must implement load_documents")

    def load_document(self, source: str) -> Document:
        """Load a single document from the source.

        Args:
            source: Document source identifier

        Returns:
            Loaded document

        Raises:
            NotImplementedError: If not implemented by subclass
        """
        raise NotImplementedError("Subclasses must implement load_document")


class DocumentProcessor(ABC):
    """Abstract base class for document processors.

    Document processors are responsible for transforming documents,
    such as chunking, cleaning, extracting metadata, etc.
    """

    @abstractmethod
    def process_document(self, document: Document) -> Document:
        """Process a single document.

        Args:
            document: Document to process

        Returns:
            Processed document

        Raises:
            NotImplementedError: If not implemented by subclass
        """
        raise NotImplementedError("Subclasses must implement process_document")

    def process_documents(self, documents: List[Document]) -> List[Document]:
        """Process multiple documents.

        Args:
            documents: List of documents to process

        Returns:
            List of processed documents
        """
        return [self.process_document(doc) for doc in documents]


class VectorStore(ABC):
    """Abstract base class for vector stores.

    Vector stores are responsible for storing and retrieving document embeddings
    for similarity search.
    """

    @abstractmethod
    def add_documents(self, documents: List[Document]) -> None:
        """Add documents to the vector store.

        Args:
            documents: List of documents to add

        Raises:
            NotImplementedError: If not implemented by subclass
        """
        raise NotImplementedError("Subclasses must implement add_documents")

    @abstractmethod
    def search(self, query: str, k: int = 5) -> List[Document]:
        """Search for similar documents.

        Args:
            query: Search query
            k: Number of documents to return

        Returns:
            List of similar documents

        Raises:
            NotImplementedError: If not implemented by subclass
        """
        raise NotImplementedError("Subclasses must implement search")

    @abstractmethod
    def delete_documents(self, document_ids: List[str]) -> None:
        """Delete documents from the vector store.

        Args:
            document_ids: List of document IDs to delete

        Raises:
            NotImplementedError: If not implemented by subclass
        """
        raise NotImplementedError("Subclasses must implement delete_documents")

    @abstractmethod
    def get_document_count(self) -> int:
        """Get the number of documents in the vector store.

        Returns:
            Number of documents

        Raises:
            NotImplementedError: If not implemented by subclass
        """
        raise NotImplementedError("Subclasses must implement get_document_count")


class EmbeddingModel(ABC):
    """Abstract base class for embedding models.

    Embedding models are responsible for generating vector embeddings
    from text content.
    """

    @abstractmethod
    def embed_text(self, text: str) -> List[float]:
        """Generate embedding for a single text.

        Args:
            text: Text to embed

        Returns:
            Embedding vector

        Raises:
            NotImplementedError: If not implemented by subclass
        """
        raise NotImplementedError("Subclasses must implement embed_text")

    @abstractmethod
    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts.

        Args:
            texts: List of texts to embed

        Returns:
            List of embedding vectors

        Raises:
            NotImplementedError: If not implemented by subclass
        """
        raise NotImplementedError("Subclasses must implement embed_texts")

    @property
    @abstractmethod
    def embedding_dimension(self) -> int:
        """Get the dimension of the embedding vectors.

        Returns:
            Embedding dimension

        Raises:
            NotImplementedError: If not implemented by subclass
        """
        raise NotImplementedError("Subclasses must implement embedding_dimension")


class RAGSystem(ABC):
    """Abstract base class for RAG systems.

    RAG systems combine document retrieval with language generation
    to answer questions based on a knowledge base.
    """

    @abstractmethod
    def query(self, question: str, k: int = 5) -> str:
        """Answer a question using the RAG system.

        Args:
            question: Question to answer
            k: Number of documents to retrieve

        Returns:
            Generated answer

        Raises:
            NotImplementedError: If not implemented by subclass
        """
        raise NotImplementedError("Subclasses must implement query")

    @abstractmethod
    def add_documents(self, documents: List[Document]) -> None:
        """Add documents to the knowledge base.

        Args:
            documents: List of documents to add

        Raises:
            NotImplementedError: If not implemented by subclass
        """
        raise NotImplementedError("Subclasses must implement add_documents")

    @abstractmethod
    def get_relevant_documents(self, query: str, k: int = 5) -> List[Document]:
        """Retrieve relevant documents for a query.

        Args:
            query: Search query
            k: Number of documents to retrieve

        Returns:
            List of relevant documents

        Raises:
            NotImplementedError: If not implemented by subclass
        """
        raise NotImplementedError("Subclasses must implement get_relevant_documents")
