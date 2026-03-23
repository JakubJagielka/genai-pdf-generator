# Generator PDF z wyszukiwaniem semantycznym

Apka webowa — opisujesz dokument na chacie, LLM generuje kod ReportLab w Pythonie, backend odpala go i wypluwa ladnego PDFa. Do tego wyszukiwanie semantyczne po wszystkich wygenerowanych plikach dzieki embeddingom i Qdrant.

## Szybki start

```bash
# 1. Sklonuj swoje repo
git clone https://github.com/TWOJ-USERNAME/genai-pdf-generator.git
cd genai-pdf-generator

# 2. Stworz srodowisko wirtualne
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Mac/Linux

# 3. Zainstaluj zaleznosci
pip install -r requirements.txt

# 4. Ustaw zmienne srodowiskowe
cp .env.example .env
# Wpisz swoje klucze API w pliku .env

# 5. Odpal apke
uvicorn app.main:app --reload
```

Otworz http://localhost:8000 w przegladarce.

## Architektura

```
Prompt usera -> LLM generuje kod ReportLab -> exec() -> bajty PDF -> wyswietlone w przegladarce
                                                           |
                                               embedding tresci -> zapis w Qdrant -> wyszukiwanie semantyczne
```

## Co trzeba zaimplementowac (TODO)

| Plik | Co zrobic |
|------|-----------|
| `app/llm_service.py` | Napisz system prompt + wywolanie LLM ktore generuje kod ReportLab |
| `app/pdf_generator.py` | Bezpiecznie wykonaj kod z LLM i zwroc bajty PDF |
| `app/embedding_service.py` | Generuj embeddingi i zapisuj je w Qdrant |
| `app/vector_store.py` | Zaimplementuj wyszukiwanie semantyczne po embeddingach |

UI (`static/`) i routing (`app/main.py`) sa juz gotowe. Skup sie na czesci AI.

## Uwaga na temat exec()

Ten projekt uzywa `exec()` do odpalania kodu wygenerowanego przez LLM. Do nauki ok, ale **nigdy nie rob tego na produkcji** z danymi od uzytkownikow. W prawdziwej apce uzylbys structured JSON -> generowanie PDF z szablonow.
