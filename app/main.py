import os
import uuid
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, HTMLResponse
from app.schemas import GeneratePDFRequest, GeneratePDFResponse, SearchRequest, SearchResponse
from app.llm_service import generate_pdf_code
from app.pdf_generator import generate_pdf
from app.embedding_service import store_pdf_embedding
from app.vector_store import get_vector_store
from app.schemas import PDFMetadata

app = FastAPI(title="Generator PDF")

OUTPUT_DIR = Path(__file__).parent.parent / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

app.mount("/static", StaticFiles(directory=Path(__file__).parent.parent / "static"), name="static")
app.mount("/output", StaticFiles(directory=OUTPUT_DIR), name="output")


@app.get("/", response_class=HTMLResponse)
async def root():
    index = Path(__file__).parent.parent / "static" / "index.html"
    return HTMLResponse(index.read_text(encoding="utf-8"))


@app.post("/generate", response_model=GeneratePDFResponse)
async def generate(request: GeneratePDFRequest):
    """Generuje PDF z promptu usera przy uzyciu kodu ReportLab z LLM."""
    try:
        # Krok 1: Pobierz kod ReportLab z LLM
        result = generate_pdf_code(request.prompt)
        if not result:
            raise HTTPException(status_code=500, detail="LLM zwrocil pusta odpowiedz")

        code = result["code"]
        title = result.get("title", "Bez tytulu")

        # Krok 2: Wykonaj kod zeby dostac bajty PDF
        pdf_bytes = generate_pdf(code)
        if not pdf_bytes:
            raise HTTPException(status_code=500, detail="Generowanie PDF zwrocilo pusty wynik")

        # Krok 3: Zapisz do pliku
        filename = f"{uuid.uuid4().hex[:8]}_{title.replace(' ', '_')[:40]}.pdf"
        filepath = OUTPUT_DIR / filename
        filepath.write_bytes(pdf_bytes)

        # Krok 4: Zapisz embedding do wyszukiwania semantycznego (moze sie nie udac, nie blokuje)
        try:
            metadata = PDFMetadata(filename=filename, title=title, prompt=request.prompt)
            store_pdf_embedding(metadata, f"{request.prompt} | {title}")
        except Exception:
            pass  # Wyszukiwanie nie bedzie dzialac dla tego PDFa, ale generowanie sie udalo

        return GeneratePDFResponse(
            filename=filename,
            title=title,
            message=f"PDF '{title}' wygenerowany!",
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Generowanie nie powiodlo sie: {str(e)}")


@app.post("/search", response_model=SearchResponse)
async def search(request: SearchRequest):
    """Wyszukiwanie semantyczne po wygenerowanych PDFach."""
    try:
        from app.embedding_service import create_embedding

        query_vector = create_embedding(request.query)
        if not query_vector:
            raise HTTPException(status_code=500, detail="Nie udalo sie stworzyc embeddingu zapytania")

        store = get_vector_store()
        results = store.search(query_vector, top_k=request.top_k)
        return SearchResponse(results=results or [])

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Wyszukiwanie nie powiodlo sie: {str(e)}")


@app.get("/pdfs")
async def list_pdfs():
    """Lista wszystkich wygenerowanych PDFow."""
    pdfs = sorted(OUTPUT_DIR.glob("*.pdf"), key=os.path.getmtime, reverse=True)
    return [{"filename": p.name, "url": f"/output/{p.name}"} for p in pdfs]
