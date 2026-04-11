# import sys, os
# sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

# from DOCUMENT_CHECK.clause_detector.detector         import split_into_clauses, detect_from_sections
# from DOCUMENT_CHECK.clause_classifier.classifier     import batch_classify
# from DOCUMENT_CHECK.compliance_checker.checker       import run_compliance_checks
# from DOCUMENT_CHECK.missing_clause_analyzer.analyzer import find_missing_clauses
# from DOCUMENT_CHECK.utils.formatter                  import build_annotated_document, build_terminal_report
# from DOCUMENT_CHECK.schemas.clause_schema            import HealthCheckResult

# def run_health_check(
#     input_data : str | list,
#     doc_type   : str = "employment_contract",
#     input_mode : str = "raw"   # "raw" | "sections"
# ) -> HealthCheckResult:
#     """
#     Entry point for document health check.

#     Args:
#         input_data  : plain text string (raw) or list of {section_title, text} dicts (sections)
#         doc_type    : one of the keys in REQUIRED_CLAUSES
#         input_mode  : "raw" or "sections"

#     Returns:
#         HealthCheckResult with annotated_text and terminal_report populated
#     """

#     print(f"\n⚖️  LawDecodes Document Health Check")
#     print(f"   Document Type : {doc_type.replace('_', ' ').title()}")
#     print("─" * 50)

#     # ── Step 1: Detect Clauses ─────────────────────────────────────────────────
#     print("  [1/5] Detecting clauses...")
#     clauses = detect_from_sections(input_data) if input_mode == "sections" \
#               else split_into_clauses(input_data)
#     print(f"        → {len(clauses)} clauses detected")

#     if not clauses:
#         print("  ⚠ No clauses detected — document may be too short or all noise")
#         empty = HealthCheckResult(doc_type=doc_type)
#         empty.annotated_text  = "[No clauses detected in document]"
#         empty.terminal_report = build_terminal_report(empty)
#         return empty

#     # ── Step 2: Classify (1 Mistral call for all clauses) ─────────────────────
#     print("  [2/5] Classifying clauses (batch Mistral)...")
#     clauses = batch_classify(clauses, doc_type)

#     # ── Step 3: Advisory Compliance Check (Layer 1→2→3→4 per clause) ──────────
#     print("  [3/5] Running advisory compliance checks...")
#     clauses = run_compliance_checks(clauses)

#     # ── Step 4: Missing Clause Analysis (RAG + Mistral per missing clause) ────
#     print("  [4/5] Analyzing missing clauses (RAG + Mistral)...")
#     detected_types = [c.clause_type for c in clauses if c.clause_type]
#     raw_text       = input_data if input_mode == "raw" else ""
#     missing        = find_missing_clauses(
#         detected_types = detected_types,
#         doc_type       = doc_type,
#         raw_text       = raw_text
#     )

#     # ── Step 5: Generate Report ────────────────────────────────────────────────
#     print("  [5/5] Generating report...")
#     result = HealthCheckResult(
#         doc_type        = doc_type,
#         clauses         = clauses,
#         missing_clauses = missing
#     )
#     result.annotated_text  = build_annotated_document(clauses)
#     result.terminal_report = build_terminal_report(result)

#     if result.terminal_report:
#         print(result.annotated_text)
#         print(result.terminal_report)

#     return result


"""
DOCUMENT_CHECK/orchestrator/pipeline.py
Main orchestration pipeline — LawDecodes Health Check
Corporate Sector only.
"""
from __future__ import annotations

import dataclasses
import json
import logging
import re
from typing import Optional

import requests
from DOCUMENT_CHECK.clause_detector.detector     import split_into_clauses as detect_clauses
from DOCUMENT_CHECK.clause_classifier.classifier import batch_classify      as classify_clauses_batch
# from DOCUMENT_CHECK.clause_detector.detector     import detect_clauses
# from DOCUMENT_CHECK.clause_classifier.classifier import classify_clauses_batch
from DOCUMENT_CHECK.compliance_checker.checker   import (
    _validate_missing_clause_response,
    run_compliance_checks,
    FALLBACK_ACTS,
)
from DOCUMENT_CHECK.schemas.document_types import REQUIRED_CLAUSES
from src.retriever import hybrid_search

logger = logging.getLogger(__name__)

OLLAMA_URL    = "http://localhost:11434/api/chat"
MISTRAL_MODEL = "mistral"

IDA_EXCLUSION_KEYWORDS = [
    "industrial disputes",
    "workman",
    "retrenchment",
    "standing orders",
]


# ─────────────────────────────────────────────────────────────────────────────
# MISTRAL CALLER — defined first so all functions below can use it
# ─────────────────────────────────────────────────────────────────────────────

def _call_mistral(prompt: str, temperature: float = 0.1) -> str:
    try:
        resp = requests.post(
            OLLAMA_URL,
            json={
                "model"   : MISTRAL_MODEL,
                "messages": [{"role": "user", "content": prompt}],
                "stream"  : False,
                "options" : {"temperature": temperature},
            },
            timeout=120,
        )
        resp.raise_for_status()
        return resp.json()["message"]["content"].strip()
    except Exception as e:
        logger.warning(f"Mistral call failed: {e}")
        return ""


# ─────────────────────────────────────────────────────────────────────────────
# MISSING CLAUSE ANALYZER
# ─────────────────────────────────────────────────────────────────────────────

def _build_missing_clause_prompt(clause_type: str, rag_context: str) -> str:
    rag_section = (
        f"\n\nRelevant legal context:\n{rag_context}"
        if rag_context
        else ""
    )
    return f"""You are a senior Indian corporate employment law expert.

A corporate employment contract is MISSING the following clause:
Clause Type: {clause_type}
{rag_section}

IMPORTANT CONTEXT:
- This is a CORPORATE / WHITE-COLLAR employment contract in India.
- Do NOT cite the Industrial Disputes Act or Industrial Employment (Standing Orders) Act.
  Those apply to factory workers and workmen — NOT corporate employees.
- Use only relevant acts: Indian Contract Act 1872, Code on Wages 2019,
  Shops & Establishments Act, EPF Act 1952, Gratuity Act 1972,
  Maternity Benefit Act 1961, POSH Act 2013, Arbitration Act 1996,
  Companies Act 2013, IT Act 2000, Copyright Act 1957, DPDP Act 2023.

Correct act references for common clauses:
- Governing Law Clause     → Indian Contract Act 1872 + Code of Civil Procedure 1908 §20
- Non-Compete Clause       → Indian Contract Act 1872 §27
- Non-Solicitation Clause  → Indian Contract Act 1872 §27
- IP Assignment Clause     → Copyright Act 1957 §17 / Patents Act 1970 §6
- Dispute Resolution       → Arbitration and Conciliation Act 1996 §7
- Code of Conduct          → Companies Act 2013 §166
- POSH Compliance          → Sexual Harassment of Women at Workplace Act 2013 §4

Respond ONLY in this exact JSON format — complete all fields, do NOT truncate:
{{
  "act"   : "<Full Act Name Year §Section — specific and complete>",
  "reason": "<2-3 sentences: why this clause is important for Indian corporate contracts>",
  "risk"  : "<2-3 sentences: specific legal/business risk if this clause is absent>"
}}"""


def _analyze_missing_clause(clause_type: str) -> dict:
    """Use RAG + Mistral to generate act, reason, risk for a missing clause."""
    query   = f"{clause_type} corporate employment contract India"
    results = hybrid_search(query, top_k=2, min_score=0.25)

    rag_context = ""
    if results:
        parts = []
        for r in results:
            src   = r.get("source", "")
            text  = r.get("text", "").strip()
            score = r.get("semantic_score", 0.0)
            if any(kw in (src + text).lower() for kw in IDA_EXCLUSION_KEYWORDS):
                continue
            parts.append(f"[{src} | {score:.3f}]\n{text}")
        rag_context = "\n\n".join(parts)

    prompt = _build_missing_clause_prompt(clause_type, rag_context)
    response = _call_mistral(prompt)

    parsed = {"act": "", "reason": "", "risk": ""}
    try:
        json_match = re.search(r'\{.*\}', response, re.DOTALL)   # ← fixed regex
        if json_match:
            parsed = json.loads(json_match.group())
    except Exception:
        logger.warning(f"Failed to parse Mistral response for: {clause_type}")

    parsed = _validate_missing_clause_response(parsed, clause_type)
    return parsed


# ─────────────────────────────────────────────────────────────────────────────
# STATUS COUNTERS + SCORE
# ─────────────────────────────────────────────────────────────────────────────

def _count_statuses(clauses: list[dict]) -> dict:
    counts = {
        "valid"          : 0,
        "valid_inferred" : 0,
        "warning"        : 0,
        "violation"      : 0,
        "advisory"       : 0,
    }
    for c in clauses:
        status = c.get("status", "warning")
        if status in counts:
            counts[status] += 1
    return counts


def _compute_health_score(clauses: list[dict], missing_count: int) -> int:
    """
    valid_clauses / (detected + missing + violations_penalty) * 100
    Violations are penalised by counting twice in denominator.
    """
    counts          = _count_statuses(clauses)
    valid_count     = counts["valid"] + counts["valid_inferred"]
    violation_count = counts["violation"]
    total_detected  = len(clauses)

    denominator = total_detected + missing_count + violation_count
    if denominator == 0:
        return 0

    return max(0, min(100, int((valid_count / denominator) * 100)))


def _score_bar(score: int, width: int = 10) -> str:
    filled = round(score / 100 * width)
    return "█" * filled + "░" * (width - filled)


# ─────────────────────────────────────────────────────────────────────────────
# REPORT RENDERER
# ─────────────────────────────────────────────────────────────────────────────

def _render_report(
    doc_type        : str,
    clauses         : list[dict],
    missing_analyses: list[dict],
    score           : int,
) -> str:
    counts        = _count_statuses(clauses)
    violations    = [c for c in clauses if c["status"] == "violation"]
    advisory      = [c for c in clauses if c["status"] == "advisory"]
    valid_clauses = [c for c in clauses if c["status"] in ("valid", "valid_inferred")]
    inferred_warn = [c for c in clauses if c.get("is_inferred") and c["status"] == "warning"]

    lines = []

    # ── Annotated document ─────────────────────────────────────────────────────
    lines.append("\n" + "═" * 60)
    lines.append("         ANNOTATED DOCUMENT")
    lines.append("═" * 60)

    STATUS_ICON = {
        "violation"     : "✘",
        "warning"       : "⚠",
        "advisory"      : "ℹ",
        "valid"         : "✔",
        "valid_inferred": "✔",
    }

    for c in clauses:
        status      = c.get("status", "warning")
        clause_type = c.get("clause_type", "Unknown")
        text        = c.get("text", "").strip()
        legal_note  = c.get("legal_note", "")
        law_says    = c.get("law_says", "")
        act_cit     = c.get("act_citation", "")
        is_inferred = c.get("is_inferred", False)
        icon        = STATUS_ICON.get(status, "⚠")

        heading_tag = (
            f"[Inferred Clause: {clause_type} ⚠]"
            if is_inferred
            else f"[{clause_type}]"
        )

        lines.append(f"\n{heading_tag}")
        lines.append(f"{text} {icon}")
        if act_cit:
            lines.append(f"  ↳ Act        : {act_cit}")
        if legal_note:
            lines.append(f"  ↳ Legal Note : {legal_note}")
        if law_says:
            lines.append(f"  ↳ Law Says   : {law_says}")
        if c.get("override_reason"):
            lines.append(f"  ↳ Override   : {c['override_reason']}")

    # ── Health Report ──────────────────────────────────────────────────────────
    lines.append("\n" + "═" * 60)
    lines.append("         DOCUMENT HEALTH REPORT")
    lines.append(f"         Document Type : {doc_type.upper().replace('_', ' ')}")
    lines.append("═" * 60)

    # Violations
    if violations:
        lines.append(f"\n❌  Violations Found ({len(violations)}):")
        for i, c in enumerate(violations, 1):
            lines.append(f"  {i}. {c['clause_type']}")
            if c.get("act_citation"):
                lines.append(f"     Act    : {c['act_citation']}")
            if c.get("legal_note"):
                lines.append(f"     Advice : {c['legal_note']}")
            if c.get("override_reason"):
                lines.append(f"     Note   : {c['override_reason']}")
    else:
        lines.append("\n❌  Violations Found: None")

    # Advisory
    if advisory:
        lines.append(f"\nℹ   Advisory Clauses ({len(advisory)}):")
        for i, c in enumerate(advisory, 1):
            lines.append(f"  {i}. {c['clause_type']}")
            if c.get("legal_note"):
                lines.append(f"     Tip : {c['legal_note']}")
    else:
        lines.append("\nℹ   Advisory Clauses: None")

    # Inferred warnings
    if inferred_warn:
        lines.append(f"\n⚠   Inferred Clauses ({len(inferred_warn)}):")
        for i, c in enumerate(inferred_warn, 1):
            lines.append(f"  {i}. {c['clause_type']}")
            lines.append(f"     Note: No explicit heading — type inferred from content")
            if c.get("legal_note"):
                lines.append(f"     Tip : {c['legal_note']}")
    else:
        lines.append("\n⚠   Inferred Clauses: None")

    # Valid
    if valid_clauses:
        lines.append(f"\n✔   Valid Clauses ({len(valid_clauses)}):")
        for i, c in enumerate(valid_clauses, 1):
            tag = " (inferred)" if c["status"] == "valid_inferred" else ""
            lines.append(f"  {i}. {c['clause_type']}{tag}")
    else:
        lines.append("\n✔   Valid Clauses: None")

    # Missing
    if missing_analyses:
        lines.append(f"\n❗  Missing Clauses ({len(missing_analyses)}):")
        for i, m in enumerate(missing_analyses, 1):
            lines.append(f"  {i}. {m['clause_type']}")
            if m.get("act"):
                lines.append(f"     Act    : {m['act']}")
            if m.get("reason"):
                lines.append(f"     Reason : {m['reason']}")
            if m.get("risk"):
                lines.append(f"     Risk   : {m['risk']}")
    else:
        lines.append("\n❗  Missing Clauses: None")

    # Score
    bar         = _score_bar(score)
    valid_n     = counts["valid"] + counts["valid_inferred"]
    missing_n   = len(missing_analyses)

    lines.append("\n" + "─" * 60)
    lines.append(f"  Health Score : [{bar}] {score}%")
    lines.append(
        f"  Total Clauses: {len(clauses)}  |  "
        f"✔ {valid_n}  "
        f"ℹ {counts['advisory']}  "
        f"⚠ {counts['warning']}  "
        f"✘ {counts['violation']}  "
        f"❗ {missing_n} missing"
    )
    lines.append("═" * 60)

    return "\n".join(lines)


# ─────────────────────────────────────────────────────────────────────────────
# MAIN ENTRY POINT
# ─────────────────────────────────────────────────────────────────────────────

def run_health_check(
    text       : str       = "",
    doc_type   : str       = "employment_contract",
    input_data : str       = "",   # backward-compat alias for text
    use_gemini : bool      = True,
    verbose    : bool      = True,
) -> dict:
    """
    Full health check pipeline. Returns dict with keys:
      clauses, missing, score, report_text, detected_types, missing_types
    """
    # Resolve input_data alias
    if not text and input_data:
        text = input_data
    if not text:
        raise ValueError("Either 'text' or 'input_data' must be provided.")

    required = REQUIRED_CLAUSES.get(doc_type, [])

    # ── 1: Detect ──────────────────────────────────────────────────────────────
    if verbose:
        print(f"\n⚖️  LawDecodes Document Health Check")
        print(f"   Document Type : {doc_type.replace('_', ' ').title()}")
        print("─" * 50)
        print("  [1/5] Detecting clauses...")

    clauses = detect_clauses(text)
    if verbose:
        print(f"        → {len(clauses)} clauses detected")

    # ── 2: Classify ────────────────────────────────────────────────────────────
    if verbose:
        print("  [2/5] Classifying clauses (batch Mistral)...")

    clauses          = classify_clauses_batch(clauses, doc_type)

    # ── Convert Clause dataclass objects → plain dicts ─────────────────────────
    # classifier returns Clause dataclass objects; compliance checker expects dicts
    dict_clauses = []
    for c in clauses:
        if dataclasses.is_dataclass(c) and not isinstance(c, type):
            d = dataclasses.asdict(c)
            # Convert ClauseStatus enum to its string value
            if hasattr(d.get("status"), "value"):
                d["status"] = d["status"].value
            elif isinstance(d.get("status"), str):
                pass  # already a string
            else:
                s = d.get("status")
                d["status"] = s.value if hasattr(s, "value") else str(s)
            dict_clauses.append(d)
        elif isinstance(c, dict):
            dict_clauses.append(c)
        else:
            dict_clauses.append(vars(c))
    clauses = dict_clauses

    classified_count = sum(1 for c in clauses if c.get("clause_type") != "Unknown")
    if verbose:
        print(f"        → Classified {classified_count}/{len(clauses)} with specific types (Mistral)")

    # ── 3: Compliance ──────────────────────────────────────────────────────────
    if verbose:
        print("  [3/5] Running advisory compliance checks...")

    clauses = run_compliance_checks(clauses)

    # ── 4: Missing clauses ─────────────────────────────────────────────────────
    detected_types = {c.get("clause_type") for c in clauses}
    missing_types  = [r for r in required if r not in detected_types]

    if verbose:
        print("  [4/5] Analyzing missing clauses (RAG + Mistral)...")
        print(f"        → {len(missing_types)} missing clauses — querying Mistral + RAG...")

    missing_analyses = []
    for i, clause_type in enumerate(missing_types, 1):
        if verbose:
            print(f"        [{i}/{len(missing_types)}] Analyzing: {clause_type}")
        analysis               = _analyze_missing_clause(clause_type)
        analysis["clause_type"] = clause_type
        missing_analyses.append(analysis)

    # ── 5: Score + Report ──────────────────────────────────────────────────────
    if verbose:
        print("  [5/5] Generating report...")

    score       = _compute_health_score(clauses, len(missing_analyses))
    report_text = _render_report(doc_type, clauses, missing_analyses, score)

    print(report_text)

    return {
        "clauses"       : clauses,
        "missing"       : missing_analyses,
        "score"         : score,
        "report_text"   : report_text,
        "detected_types": list(detected_types),
        "missing_types" : missing_types,
    }
