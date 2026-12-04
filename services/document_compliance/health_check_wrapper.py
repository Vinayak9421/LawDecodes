"""
health_check_wrapper.py
───────────────────────
Clean wrapper for the Document Health Check + Clause Advisor pipeline.
Replaces Test_mistral/document_check_wrapper.py without sys.modules patching.
"""

import os
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

_THIS_DIR = Path(__file__).resolve().parent
_ROOT_DIR = _THIS_DIR.parent.parent

_abs_vector_store = str(
    _ROOT_DIR / "services" / "legal_guidance" / "vector_store" / "faiss_index"
)
os.environ.setdefault("VECTOR_STORE_PATH", _abs_vector_store)

from services.document_compliance.pipeline import run_health_check as _run_health_check
from core_extraction.text_extractor import UniversalTextExtractor
from core_extraction.run_extraction import extract_text_from_docx, format_text_with_gemini

import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
_API_KEY = os.environ.get("GOOGLE_API_KEY", "")
if _API_KEY:
    genai.configure(api_key=_API_KEY)

_TEXT_EXTRACTOR = None
try:
    _TEXT_EXTRACTOR = UniversalTextExtractor(languages=["en"], gpu=False)
except Exception as e:
    logger.warning(f"UniversalTextExtractor not available: {e}")


def extract_document_text(file_path: str) -> str:
    """
    Extract plain text from a document file (DOCX, PDF, TXT, image).
    Returns the extracted text as a string.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Input file not found: {file_path}")

    base = os.path.splitext(file_path)[0]
    extracted_path = base + "_extracted.txt"

    ext = os.path.splitext(file_path)[1].lower()
    success = False
    try:
        if ext == ".docx":
            extract_text_from_docx(file_path, extracted_path)
            success = True
        elif ext == ".txt":
            import shutil
            shutil.copy(file_path, extracted_path)
            success = True
        elif ext == ".pdf" and _TEXT_EXTRACTOR:
            text = _TEXT_EXTRACTOR.extract_text_from_pdf(file_path)
            _TEXT_EXTRACTOR.save_text(text, extracted_path)
            success = True
        elif ext in (".png", ".jpg", ".jpeg", ".bmp", ".tiff") and _TEXT_EXTRACTOR:
            text = _TEXT_EXTRACTOR.extract_text_from_image(file_path)
            _TEXT_EXTRACTOR.save_text(text, extracted_path)
            success = True
        else:
            raise RuntimeError(f"Unsupported file type or missing extractor: {ext}")

        if not success:
            raise RuntimeError(f"Text extraction failed for: {file_path}")

        with open(extracted_path, "r", encoding="utf-8") as f:
            text = f.read()

        if not text.strip():
            raise RuntimeError("Extracted text is empty.")

        return text
    finally:
        if os.path.exists(extracted_path):
            try:
                os.remove(extracted_path)
            except OSError:
                pass


def run_document_health_check(text: str, doc_type: str = "employment_contract") -> dict:
    """
    Run the full DOCUMENT_CHECK pipeline on extracted text.

    Returns
    -------
    dict with keys:
        score          : int   – health score (0-100)
        report_text    : str   – full formatted report
        clauses        : list  – detected clause dicts
        missing        : list  – missing clause analyses
        detected_types : list  – clause types found
        missing_types  : list  – clause types missing
    """
    if not text or not text.strip():
        raise ValueError("Document text cannot be empty.")

    return _run_health_check(text=text, doc_type=doc_type, verbose=True)
