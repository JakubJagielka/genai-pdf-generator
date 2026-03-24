"""
Serwis LLM — generuje kod ReportLab na podstawie promptu usera.

LLM powinien zwrocic JSON z polem "code" zawierajacym funkcje Pythona:
    def create_pdf_content(buffer):
        ...
Ta funkcja uzywa ReportLab do zapisania PDFa w podanym buforze BytesIO.
"""

import os
import json
from openai import AzureOpenAI
from dotenv import load_dotenv

load_dotenv()
client = None

def get_llm_client() -> AzureOpenAI:
    """Tworzy i zwraca klienta Azure OpenAI."""
    # TODO: Zainicjalizuj klienta AzureOpenAI uzywajac zmiennych srodowiskowych
    # Podpowiedz: Potrzebujesz AZURE_OPENAI_API_KEY, AZURE_OPENAI_ENDPOINT
    # Uzyj api_version="2024-12-01-preview"
    pass


def build_system_prompt() -> str:
    """
    Buduje system prompt ktory instruuje LLM jak generowac kod ReportLab.

    Prompt powinien mowic LLMowi zeby:
    - Wygenerował funkcje create_pdf_content(buffer)
    - Uzyl ReportLab (SimpleDocTemplate, Paragraph, Spacer, Table, itd.)
    - Importowal wszystko czego potrzebuje wewnatrz funkcji
    - Uzyl getSampleStyleSheet() jako bazowych stylow
    - Unikal typowych pulapek (np. problemy z ListFlowable, zle importy)
    - Zwrocil poprawny JSON z polami "code" i "title"
    """
    # TODO: Napisz system prompt ktory daje dobre wyniki z ReportLab
    # To najwazniejsza czesc — dobry prompt = dobre PDFy
    pass


def generate_pdf_code(user_prompt: str) -> dict:
    """
    Wysyla prompt usera do LLM i dostaje z powrotem kod ReportLab.

    Args:
        user_prompt: Co user chce w swoim PDF (np. "Raport o zmianach klimatu")

    Returns:
        dict z kluczami:
            - "code": string z kodem Pythona definiujacym create_pdf_content(buffer)
            - "title": krotki tytul PDFa
    """
    # TODO:
    # 1. Pobierz klienta LLM
    # 2. Wywolaj chat.completions.create() z:
    #    - model = nazwa twojego deploymentu ze zmiennych srodowiskowych
    #    - system prompt z build_system_prompt()
    #    - wiadomosc usera = user_prompt
    #    - response_format = {"type": "json_object"} dla structured output
    # 3. Sparsuj odpowiedz JSON
    # 4. Zwroc dict z "code" i "title"
    pass
