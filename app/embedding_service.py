"""
Serwis embeddingowy — generuje embeddingi dla tresci PDF i zapisuje je w Qdrant.

Uzywa modelu text-embedding-3-large z Azure OpenAI do tworzenia reprezentacji wektorowych
wygenerowanych PDFow, co pozwala pozniej na wyszukiwanie semantyczne.
"""

import os
from openai import AzureOpenAI
from dotenv import load_dotenv
from app.vector_store import get_vector_store
from app.schemas import PDFMetadata

load_dotenv()

_client: AzureOpenAI | None = None


def get_embedding_client() -> AzureOpenAI:
    """Tworzy i zwraca klienta Azure OpenAI do embeddingów."""
    # TODO: Ten sam setup klienta co w llm_service, mozesz uzyc tego samego wzorca
    pass


def create_embedding(text: str) -> list[float]:
    """
    Generuje wektor embeddingu dla podanego tekstu.

    Args:
        text: Tekst do embedowania

    Returns:
        Lista floatow reprezentujaca wektor embeddingu
    """
    # TODO:
    # 1. Pobierz klienta embeddingowego
    # 2. Wywolaj client.embeddings.create() z:
    #    - model = nazwa deploymentu embeddingowego (np. "text-embedding-3-small")
    #    - input = text
    # 3. Zwroc wektor embeddingu (response.data[0].embedding)
    pass


def store_pdf_embedding(metadata: PDFMetadata, content_for_embedding: str):
    """
    Generuje embedding tresci PDF i zapisuje go w bazie wektorowej.

    Args:
        metadata: Metadane PDF (filename, title, prompt, created_at)
        content_for_embedding: Tekst do embedowania (moze byc prompt, streszczenie, albo oba)
    """
    # TODO:
    # 1. Wywolaj create_embedding() z trescia
    # 2. Pobierz vector store
    # 3. Zapisz embedding + metadane uzywajac vector_store.add_point()
    pass
