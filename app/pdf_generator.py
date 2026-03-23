"""
Generator PDF — wykonuje kod ReportLab wygenerowany przez LLM i produkuje bajty PDF.

Bierze string z kodem ktory definiuje create_pdf_content(buffer),
odpala go przez exec() i zwraca wynikowego PDFa jako bajty.

UWAGA: exec() jest tutaj uzywany w celach edukacyjnych. Nigdy nie rob tego na produkcji
z niezaufanym inputem.
"""

import io


SAFE_IMPORTS = {
    "io": io,
    "BytesIO": io.BytesIO,
}


def setup_exec_environment() -> dict:
    """
    Przygotowuje ograniczony slownik globalsow dla exec().

    Returns:
        dict dozwolonych nazw ktorych wygenerowany kod moze uzywac.
        Powinien zawierac moduly reportlab, io, colors, itd.
    """
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib import colors
    from reportlab.lib.units import inch, cm
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak,
    )
    from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY

    import reportlab.lib.pagesizes as pagesizes_mod
    import reportlab.lib.styles as styles_mod
    import reportlab.lib.colors as colors_mod
    import reportlab.lib.units as units_mod
    import reportlab.platypus as platypus_mod
    import reportlab.lib.enums as enums_mod

    return {
        # Moduly calosciowe — pozwalaja na "from reportlab.lib..." wewnatrz exec
        "reportlab": __import__("reportlab"),
        "io": io,

        # Bezposrednie obiekty — do uzycia bez importow w kodzie LLM
        "letter": letter,
        "A4": A4,
        "getSampleStyleSheet": getSampleStyleSheet,
        "ParagraphStyle": ParagraphStyle,
        "colors": colors,
        "inch": inch,
        "cm": cm,
        "SimpleDocTemplate": SimpleDocTemplate,
        "Paragraph": Paragraph,
        "Spacer": Spacer,
        "Table": Table,
        "TableStyle": TableStyle,
        "Image": Image,
        "PageBreak": PageBreak,
        "TA_CENTER": TA_CENTER,
        "TA_LEFT": TA_LEFT,
        "TA_RIGHT": TA_RIGHT,
        "TA_JUSTIFY": TA_JUSTIFY,
        "BytesIO": io.BytesIO,

        # Builtins — potrzebne do podstawowych operacji Pythona (range, len, print, …)
        "__builtins__": __builtins__,
    }


def generate_pdf(code: str) -> bytes:
    """
    Wykonuje kod z LLM i zwraca bajty PDF.

    Args:
        code: string z kodem Pythona definiujacym create_pdf_content(buffer)

    Returns:
        Zawartosc pliku PDF jako bajty

    Raises:
        Exception: Jesli wykonanie kodu lub generowanie PDF nie powiedzie sie
    """
    try:
        safe_globals = setup_exec_environment()

        # Wykonaj kod LLM — powinien zdefiniowac create_pdf_content(buffer)
        exec(code, safe_globals)

        # Wyciagnij zdefiniowana funkcje z namespace'u po exec
        create_pdf_content = safe_globals.get("create_pdf_content")
        if create_pdf_content is None:
            raise ValueError(
                "Wygenerowany kod nie definiuje funkcji create_pdf_content(buffer)"
            )

        # Stworz bufor i wygeneruj PDF
        buffer = io.BytesIO()
        create_pdf_content(buffer)

        pdf_bytes = buffer.getvalue()
        if not pdf_bytes:
            raise ValueError("Funkcja create_pdf_content nie zapisala zadnych danych do bufora")

        return pdf_bytes

    except Exception as e:
        raise RuntimeError(f"Blad podczas generowania PDF: {e}") from e
