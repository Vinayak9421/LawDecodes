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

# ── Isolated import block ────────────────────────────────────────────────
# Save state
_saved_path = sys.path.copy()
_saved_cwd  = os.getcwd()

# Shelter existing `src` and `src.*` modules (RAG Model uses same name)
_sheltered_src = {}
for _key in list(sys.modules):
    if _key == "src" or _key.startswith("src."):
        _sheltered_src[_key] = sys.modules.pop(_key)

# Also shelter DOCUMENT_CHECK modules in case they conflict
_sheltered_dc = {}
for _key in list(sys.modules):
    if _key == "DOCUMENT_CHECK" or _key.startswith("DOCUMENT_CHECK."):
        _sheltered_dc[_key] = sys.modules.pop(_key)

# Point Python at Test_mistral
sys.path.insert(0, _THIS_DIR)
# Extraction_Pipeline is a subdirectory of Test_mistral
_extraction_dir = os.path.join(_THIS_DIR, "Extraction_Pipeline")
sys.path.insert(0, _extraction_dir)
os.chdir(_THIS_DIR)

# Import Test_mistral's src modules (needed by pipeline.py → src.retriever)
from src.retriever import hybrid_search, load_index

# Patch retriever paths to absolute (same technique as legal_guidance_wrapper)
_abs_vector_store = os.path.join(_THIS_DIR, "vector_store", "faiss_index")
hybrid_search.__globals__["VECTOR_STORE_PATH"] = _abs_vector_store
load_index.__defaults__ = (_abs_vector_store,)

# Import DOCUMENT_CHECK pipeline
from DOCUMENT_CHECK.orchestrator.pipeline import run_health_check as _run_health_check

# Import Extraction Pipeline functions
from main_flow import initial_text_extraction as _initial_text_extraction

# Remove our src/DOCUMENT_CHECK modules and restore originals
for _key in list(sys.modules):
    if _key == "src" or _key.startswith("src."):
        sys.modules.pop(_key, None)
sys.modules.update(_sheltered_src)

# Keep DOCUMENT_CHECK modules in sys.modules (they have no naming conflict
# with existing system — no other DOCUMENT_CHECK package exists)
# But restore any previously sheltered ones just in case
# sys.modules.update(_sheltered_dc)  # not needed since there were none

# Restore sys.path and CWD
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

    # Create a temp file for the extracted text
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
        # Clean up the intermediate extracted file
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
