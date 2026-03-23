from pydantic import BaseModel
from datetime import datetime


class GeneratePDFRequest(BaseModel):
    prompt: str


class GeneratePDFResponse(BaseModel):
    filename: str
    title: str
    message: str


class SearchRequest(BaseModel):
    query: str
    top_k: int = 5


class SearchResult(BaseModel):
    filename: str
    title: str
    prompt: str
    score: float
    created_at: str


class SearchResponse(BaseModel):
    results: list[SearchResult]


class PDFMetadata(BaseModel):
    filename: str
    title: str
    prompt: str
    created_at: str = ""

    def __init__(self, **data):
        super().__init__(**data)
        if not self.created_at:
            self.created_at = datetime.now().isoformat()
