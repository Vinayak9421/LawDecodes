

"""
DOCUMENT_CHECK/compliance_checker/checker.py
Corporate Sector Compliance Checker — LawDecodes
"""
from __future__ import annotations

import json
import logging
import re
from typing import Optional

import requests

from DOCUMENT_CHECK.schemas.document_types import (
    DEFINITIVE_VIOLATIONS,
    HIGH_RISK_CLAUSES,
)
from DOCUMENT_CHECK.utils.nli_checker import (
    check_nli_compliance,
    LEGAL_REQUIREMENTS,
)
from src.retriever import hybrid_search

logger = logging.getLogger(__name__)

OLLAMA_URL    = "http://localhost:11434/api/chat"
MISTRAL_MODEL = "mistral"

CORPORATE_ONLY_CLAUSES = {
    "Confidentiality Clause",
    "Non-Compete Clause",
    "Non-Solicitation Clause",
    "IP Assignment Clause",
    "ESOP Agreement",
    "Consulting Agreement",
    "Severance Agreement",
    "Release of Claims",
    "Dispute Resolution Clause",
    "Governing Law Clause",
}

IDA_EXCLUSION_KEYWORDS = [
    "industrial disputes act",
    "conciliation officer",
    "labour court",
    "tribunal",
    "workman",
    "retrenchment",
    "standing orders",
]

ACCEPTABLE_SIGNALS = [
    "is acceptable",
    "clause is acceptable",
    "acceptable as drafted",
    "acceptable for corporate",
    "no specific indian corporate law provision found",
    "no violation",
    "compliant",
    "not a violation",
]

FALLBACK_ACTS: dict[str, str] = {
    "Governing Law Clause"      : "Indian Contract Act 1872 / Code of Civil Procedure 1908 §20",
    "Code of Conduct Clause"    : "Companies Act 2013 §166 / SEBI LODR Regulations 2015",
    "IP Assignment Clause"      : "Copyright Act 1957 §17 / Patents Act 1970 §6",
    "Dispute Resolution Clause" : "Arbitration and Conciliation Act 1996 §7",
    "Non-Compete Clause"        : "Indian Contract Act 1872 §27",
    "Non-Solicitation Clause"   : "Indian Contract Act 1872 §27",
    "POSH Compliance Clause"    : "Sexual Harassment of Women at Workplace Act 2013 §4",
    "Maternity Benefit Clause"  : "Maternity Benefit Act 1961 §5",
    "Gratuity Clause"           : "Payment of Gratuity Act 1972 §4",
    "Provident Fund Clause"     : "Employees Provident Funds Act 1952 §6",
    "Salary and Compensation"   : "Code on Wages 2019 §17",
    "Leave Policy"              : "Shops & Establishments Act (State-specific)",
    "Termination Clause"        : "Indian Contract Act 1872 §73",
    "Confidentiality Clause"    : "Indian Contract Act 1872 §27",
    "Severance Pay"             : "Payment of Gratuity Act 1972 / Indian Contract Act 1872",
}


# ─────────────────────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def _mistral_said_acceptable(legal_note: str) -> bool:
    if not legal_note:
        return False
    note_lower = legal_note.lower()
    return any(signal in note_lower for signal in ACCEPTABLE_SIGNALS)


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


def _validate_missing_clause_response(parsed: dict, clause_type: str) -> dict:
    act = parsed.get("act", "")

    is_truncated = (
        len(act) < 10
        or act.rstrip().endswith(("The ", "Act ", "India", "The I", "Industri"))
        or act.lower().startswith("industrial employment")
    )

    if is_truncated and clause_type in FALLBACK_ACTS:
        parsed["act"] = FALLBACK_ACTS[clause_type]

    for field in ("reason", "risk"):
        val = parsed.get(field, "")
        if not val or len(val) < 20 or val.lower().startswith("required for"):
            if field == "reason":
                parsed["reason"] = (
                    f"{clause_type} is important for corporate employment contracts "
                    f"in India to protect both employer and employee interests."
                )
            else:
                parsed["risk"] = (
                    f"Absence of {clause_type} may expose both parties to legal "
                    f"disputes and leave obligations undefined."
                )

    return parsed


# ─────────────────────────────────────────────────────────────────────────────
# LAYER 1 — REGEX
# ─────────────────────────────────────────────────────────────────────────────

def _layer1_regex_check(clause: dict) -> list[dict]:
    clause_type = clause.get("clause_type", "")
    text        = clause.get("text", "").lower()
    violations  = []

    patterns = DEFINITIVE_VIOLATIONS.get(clause_type, [])
    for (pattern, reason, act_citation) in patterns:
        if re.search(pattern, text, re.IGNORECASE):
            violations.append({
                "pattern"     : pattern,
                "reason"      : reason,
                "act_citation": act_citation,
                "layer"       : "regex",
            })

    return violations


# ─────────────────────────────────────────────────────────────────────────────
# LAYER 2 — RAG
# ─────────────────────────────────────────────────────────────────────────────

def _layer2_rag_context(clause: dict) -> tuple[list[dict], str]:
    clause_type = clause.get("clause_type", "")
    text        = clause.get("text", "")

    query   = f"{clause_type}: {text[:300]}"
    results = hybrid_search(query, top_k=3, min_score=0.28)

    if clause_type in CORPORATE_ONLY_CLAUSES:
        filtered = [
            r for r in results
            if not any(
                kw in (r.get("text", "") + r.get("source", "")).lower()
                for kw in IDA_EXCLUSION_KEYWORDS
            )
        ]
        results = filtered if filtered else results

    context_parts = [
        f"[Source: {r.get('source','Unknown')} | Score: {r.get('semantic_score',0.0):.3f}]\n"
        f"{r.get('text','').strip()}"
        for r in results
    ]
    rag_context = "\n\n".join(context_parts)
    return results, rag_context


# ─────────────────────────────────────────────────────────────────────────────
# LAYER 3 — NLI
# ─────────────────────────────────────────────────────────────────────────────

def _layer3_nli_check(clause: dict) -> tuple[bool, Optional[str]]:
    clause_type = clause.get("clause_type", "")
    text        = clause.get("text", "")

    if clause_type not in LEGAL_REQUIREMENTS:
        return True, None

    is_compliant, reason = check_nli_compliance(clause_type, text)
    return is_compliant, reason


# ─────────────────────────────────────────────────────────────────────────────
# LAYER 4 — MISTRAL ADVISORY
# ─────────────────────────────────────────────────────────────────────────────

def _layer4_mistral_advisory(clause: dict, rag_context: str) -> tuple[str, str]:
    clause_type = clause.get("clause_type", "")
    text        = clause.get("text", "")

    rag_section = (
        f"\n\nRelevant legal context from knowledge base:\n{rag_context}"
        if rag_context else ""
    )

    prompt = f"""You are a senior Indian corporate employment law expert.
Analyse this clause from a corporate employment contract:

Clause Type : {clause_type}
Clause Text : {text}
{rag_section}

IMPORTANT CONTEXT:
- This contract is for CORPORATE / WHITE-COLLAR employees in India.
- Do NOT cite the Industrial Disputes Act (IDA) for corporate employment clauses.
- IDA applies to factory workmen — NOT to office/IT/corporate employees.
- Relevant acts: Indian Contract Act 1872, Code on Wages 2019,
  Shops & Establishments Act, EPF Act 1952, Gratuity Act 1972,
  Maternity Benefit Act 1961, POSH Act 2013, DPDP Act 2023,
  Companies Act 2013, Arbitration Act 1996.

Respond ONLY in this exact JSON format:
{{
  "legal_note": "<One concise sentence: is the clause acceptable, risky, or problematic?>",
  "law_says"  : "<Cite the specific act and section. If none, say: No specific provision — governed by Indian Contract Act 1872 general principles.>"
}}"""

    response = _call_mistral(prompt)

    try:
        json_match = re.search(r'\{.*\}', response, re.DOTALL)
        if json_match:
            parsed = json.loads(json_match.group())
            return parsed.get("legal_note", "").strip(), parsed.get("law_says", "").strip()
    except Exception:
        pass

    return response[:300] if response else "No advisory generated.", ""


# ─────────────────────────────────────────────────────────────────────────────
# MAIN CLAUSE CHECKER
# ─────────────────────────────────────────────────────────────────────────────

def check_clause_compliance(clause: dict) -> dict:
    clause = clause.copy()
    clause.setdefault("violations",      [])
    clause.setdefault("rag_results",     [])
    clause.setdefault("rag_context",     "")
    clause.setdefault("legal_note",      "")
    clause.setdefault("law_says",        "")
    clause.setdefault("act_citation",    "")
    clause.setdefault("nli_passed",      True)
    clause.setdefault("nli_reason",      None)
    clause.setdefault("status",          "valid")
    clause.setdefault("override_reason", "")

    clause_type  = clause.get("clause_type", "Unknown")
    is_inferred  = clause.get("is_inferred", False)
    is_high_risk = clause_type in HIGH_RISK_CLAUSES

    regex_violations = _layer1_regex_check(clause)
    if regex_violations:
        clause["violations"]   = regex_violations
        clause["act_citation"] = regex_violations[0]["act_citation"]
        clause["status"]       = "violation"
        if not is_high_risk:
            return clause

    rag_results, rag_context = _layer2_rag_context(clause)
    clause["rag_results"] = rag_results
    clause["rag_context"] = rag_context

    nli_passed, nli_reason = _layer3_nli_check(clause)
    clause["nli_passed"] = nli_passed
    clause["nli_reason"] = nli_reason

    if not nli_passed and clause["status"] != "violation":
        clause["status"] = "warning"

    legal_note, law_says  = _layer4_mistral_advisory(clause, rag_context)
    clause["legal_note"]  = legal_note
    clause["law_says"]    = law_says

    mistral_ok = _mistral_said_acceptable(legal_note)

    if clause["status"] == "warning" and mistral_ok:
        clause["status"] = "valid_inferred" if is_inferred else "valid"
        clause["override_reason"] = (
            "Mistral advisory confirmed clause is acceptable — NLI flag resolved"
        )

    elif clause["status"] == "violation" and mistral_ok:
        clause["override_reason"] = (
            "Mistral advisory says acceptable but regex detected a "
            "definitive violation pattern — violation retained"
        )

    elif clause["status"] == "valid" and is_inferred:
        clause["status"] = "valid_inferred"

    return clause


# ─────────────────────────────────────────────────────────────────────────────
# BATCH RUNNER
# ─────────────────────────────────────────────────────────────────────────────

def run_compliance_checks(clauses: list[dict]) -> list[dict]:
    return [check_clause_compliance(c) for c in clauses]
