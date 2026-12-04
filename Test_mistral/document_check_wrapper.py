"""
document_check_wrapper.py
─────────────────────────
Thin, importable wrapper around:
  1. Extraction_Pipeline  (DOCX/PDF/Image/TXT → plain text)
  2. DOCUMENT_CHECK pipeline  (clause detect → classify → compliance → missing → report)

Exposes:
  extract_document_text(file_path) → str
  run_document_health_check(text, doc_type) → dict

Uses the same isolated-import technique as legal_guidance_wrapper.py
so it never conflicts with existing system modules.
"""

import os, sys, tempfile, logging

logger = logging.getLogger(__name__)

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))

_saved_path = sys.path.copy()
_saved_cwd  = os.getcwd()

_sheltered_src = {}
for _key in list(sys.modules):
    if _key == "src" or _key.startswith("src."):
        _sheltered_src[_key] = sys.modules.pop(_key)

_sheltered_dc = {}
for _key in list(sys.modules):
    if _key == "DOCUMENT_CHECK" or _key.startswith("DOCUMENT_CHECK."):
        _sheltered_dc[_key] = sys.modules.pop(_key)

sys.path.insert(0, _THIS_DIR)
_extraction_dir = os.path.join(_THIS_DIR, "Extraction_Pipeline")
sys.path.insert(0, _extraction_dir)
os.chdir(_THIS_DIR)

from src.retriever import hybrid_search, load_index

_abs_vector_store = os.path.join(_THIS_DIR, "vector_store", "faiss_index")
hybrid_search.__globals__["VECTOR_STORE_PATH"] = _abs_vector_store
load_index.__defaults__ = (_abs_vector_store,)

from DOCUMENT_CHECK.orchestrator.pipeline import run_health_check as _run_health_check

from main_flow import initial_text_extraction as _initial_text_extraction

for _key in list(sys.modules):
    if _key == "src" or _key.startswith("src."):
        sys.modules.pop(_key, None)
sys.modules.update(_sheltered_src)


sys.path[:] = _saved_path
os.chdir(_saved_cwd)

del _saved_path, _saved_cwd, _sheltered_src, _sheltered_dc


# ── Public API ───────────────────────────────────────────────────────────

def extract_document_text(file_path: str) -> str:
    """
    Extract plain text from a document file (DOCX, PDF, TXT, image).
    Returns the extracted text as a string.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Input file not found: {file_path}")

    base = os.path.splitext(file_path)[0]
    extracted_path = base + "_extracted.txt"

    try:
        success = _initial_text_extraction(file_path, extracted_path)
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
