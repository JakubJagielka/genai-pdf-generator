"""
Vector Store — integracja z Qdrant do przechowywania i wyszukiwania embeddingów PDF.

Uzywa Qdrant w trybie in-memory (bez Dockera).
Jesli chcesz trwalosc miedzy restartami, zmien na: QdrantClient(path="./qdrant_data")
"""

import uuid
from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance, PointStruct, Filter
from app.schemas import SearchResult

COLLECTION_NAME = "pdf_embeddings"
VECTOR_SIZE = 3072  # wymiar outputu text-embedding-3-large

_client: QdrantClient | None = None


def get_vector_store() -> "VectorStore":
    """Pobiera lub tworzy singletonowa instancje VectorStore."""
    global _client
    if _client is None:
        _client = QdrantClient(":memory:")
    return VectorStore(_client)


class VectorStore:
    def __init__(self, client: QdrantClient):
        self.client = client
        self._ensure_collection()

    def _ensure_collection(self):
        """Tworzy kolekcje jesli jeszcze nie istnieje."""
        collections = [c.name for c in self.client.get_collections().collections]
        if COLLECTION_NAME not in collections:
            self.client.create_collection(
                collection_name=COLLECTION_NAME,
                vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE),
            )

    def add_point(self, vector: list[float], metadata: dict):
        """
        Zapisuje embedding z metadanymi.

        Args:
            vector: Wektor embeddingu
            metadata: Dict z kluczami: filename, title, prompt, created_at
        """
        self.client.upsert(
            collection_name=COLLECTION_NAME,
            points=[
                PointStruct(
                    id=uuid.uuid4().hex,
                    vector=vector,
                    payload=metadata,
                )
            ],
        )

    def search(self, query_vector: list[float], top_k: int = 5) -> list[SearchResult]:
        """
        Znajduje najbardziej podobne PDFy do wektora zapytania.

        Args:
            query_vector: Embedding zapytania
            top_k: Ile wynikow zwrocic

        Returns:
            Lista obiektow SearchResult posortowanych po podobienswte
        """
        response = self.client.query_points(
            collection_name=COLLECTION_NAME,
            query=query_vector,
            limit=top_k,
        )

        return [
            SearchResult(
                filename=hit.payload.get("filename", ""),
                title=hit.payload.get("title", ""),
                prompt=hit.payload.get("prompt", ""),
                score=hit.score,
                created_at=hit.payload.get("created_at", ""),
            )
            for hit in response.points
        ]
