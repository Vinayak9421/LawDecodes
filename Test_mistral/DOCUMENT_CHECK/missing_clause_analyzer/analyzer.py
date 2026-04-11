# import sys, os
# sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

# from DOCUMENT_CHECK.schemas.document_types import REQUIRED_CLAUSES
# from DOCUMENT_CHECK.utils.llm_client import call_llm, extract_json_object
# from src.retriever import hybrid_search

# # ── Prompt ────────────────────────────────────────────────────────────────────
# MISSING_CLAUSE_PROMPT = """You are an Indian labour law expert.

# A legal document of type "{doc_type}" is MISSING the following clause:
# "{clause_name}"

# Relevant sections from the Indian legal knowledge base:
# \"\"\"
# {rag_context}
# \"\"\"

# Based on the knowledge base context above, explain:
# 1. Why this clause is legally required
# 2. Which specific Act and Section mandates or governs it
# 3. What risk the document owner faces without it

# Return ONLY valid JSON:
# {{
#   "reason": "One sentence why this clause is required",
#   "act": "Act name and section number",
#   "risk": "One sentence on legal risk if missing"
# }}

# JSON only. No explanation."""


# def _get_rag_context(clause_name: str) -> tuple[list, str]:
#     """Query RAG for legal context on a missing clause."""
#     query       = f"{clause_name} required Indian law employment"
#     rag_results = hybrid_search(query, top_k=3, min_score=0.20)

#     if not rag_results:
#         return [], ""

#     context = "\n\n".join([
#         f"[{r.get('act', '')} §{r.get('section_number', '')}]: {r['text'][:300]}"
#         for r in rag_results
#     ])
#     return rag_results, context


# def _analyze_single_missing(clause_name: str, doc_type: str) -> dict:
#     """RAG + Mistral analysis for one missing clause."""
#     rag_results, rag_context = _get_rag_context(clause_name)

#     if not rag_context:
#         # No RAG context — let Mistral answer from training knowledge alone
#         rag_context = "No specific section found in knowledge base for this clause."

#     prompt = MISSING_CLAUSE_PROMPT.format(
#         doc_type    = doc_type.replace("_", " ").title(),
#         clause_name = clause_name,
#         rag_context = rag_context
#     )

#     try:
#         raw    = call_llm(prompt, max_tokens=250)
#         result = extract_json_object(raw)

#         reason = result.get("reason", "").strip()
#         act    = result.get("act", "").strip()
#         risk   = result.get("risk", "").strip()

#         # Build combined reason string for terminal report
#         full_reason = reason
#         if act:
#             full_reason += f" [{act}]"
#         if risk:
#             full_reason += f" Risk: {risk}"

#         return {
#             "clause" : clause_name,
#             "reason" : full_reason,
#             "act"    : act,
#             "risk"   : risk
#         }

#     except Exception as e:
#         # Mistral parse failed — still show clause with partial RAG info
#         fallback_act = rag_results[0].get("act", "") if rag_results else ""
#         return {
#             "clause" : clause_name,
#             "reason" : f"Required for legal completeness.{' See: ' + fallback_act if fallback_act else ''}",
#             "act"    : fallback_act,
#             "risk"   : ""
#         }


# def find_missing_clauses(
#     detected_types : list[str],
#     doc_type       : str,
#     raw_text       : str = ""
# ) -> list[dict]:
#     """
#     1. Fuzzy match detected types against required list
#     2. Direct text scan as second check
#     3. RAG + Mistral to explain each missing clause
#     """
#     required      = REQUIRED_CLAUSES.get(doc_type, [])
#     detected_lower = [d.lower() for d in detected_types]
#     raw_lower      = raw_text.lower()

#     # Direct text signals — catches clauses that classifier missed
#     TEXT_SIGNALS = {
#         "Working Hours"         : ["working hours", "9:30", "10:00", "monday to friday", "office hours"],
#         "Leave Policy"          : ["paid leave", "casual leave", "annual leave", "sick leave"],
#         "Salary and Compensation": ["ctc", "₹", "cost to company", "per annum", "lakh"],
#         "Probation Period"      : ["probation period", "probationary", "six-month probation"],
#         "Termination Clause"    : ["terminate", "termination", "either party may", "days written notice"],
#         "Notice Period"         : ["days notice", "days written notice", "notice period"],
#         "Confidentiality Clause": ["confidential", "non-disclosure", "strictly protected"],
#         "Provident Fund Clause" : ["provident fund", "pf ", "esic", "health insurance"],
#         "Role and Designation"  : ["position of", "designation", "role of", "joining date"],
#     }

#     missing_names = []
#     for req in required:
#         req_words   = set(req.lower().replace(" clause", "").split())
#         is_detected = False

#         # Check 1 — fuzzy type match against classified clause types
#         for det in detected_lower:
#             det_words = set(det.replace(" clause", "").split())
#             if req_words and len(req_words & det_words) / len(req_words) >= 0.5:
#                 is_detected = True
#                 break

#         # Check 2 — direct scan of raw document text
#         if not is_detected and raw_lower and req in TEXT_SIGNALS:
#             if any(sig in raw_lower for sig in TEXT_SIGNALS[req]):
#                 is_detected = True

#         if not is_detected:
#             missing_names.append(req)

#     if not missing_names:
#         return []

#     print(f"        → Found {len(missing_names)} missing clauses — querying Mistral + RAG for each...")

#     results = []
#     for i, clause_name in enumerate(missing_names, 1):
#         print(f"        [{i}/{len(missing_names)}] Analyzing: {clause_name}")
#         result = _analyze_single_missing(clause_name, doc_type)
#         results.append(result)

#     return results


import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from DOCUMENT_CHECK.schemas.document_types import REQUIRED_CLAUSES
from DOCUMENT_CHECK.utils.llm_client       import call_llm, extract_json_object
from src.retriever import hybrid_search

MISSING_CLAUSE_PROMPT = """You are an Indian corporate labour law advisor.

A corporate employment document of type "{doc_type}" is MISSING the following clause:
"{clause_name}"

Relevant sections from the Indian legal knowledge base:
\"\"\"{rag_context}\"\"\"

Explain to a corporate HR professional or employee:
1. Why this clause is important in an Indian corporate employment context
2. Which specific Indian Act and Section governs or recommends it
3. What practical risk the corporate entity or employee faces without it

Keep each field to one sentence. Reference only corporate-applicable acts.
Do NOT reference IDA workman provisions or Factories Act unless the document
explicitly involves factory workers.

Return ONLY valid JSON:
{{
  "reason" : "Why this clause matters for corporate employment",
  "act"    : "Applicable Indian Act and section (from context only, or best known corporate act)",
  "risk"   : "Practical risk for the corporate entity or employee if missing"
}}

JSON only. No explanation."""

# ── Text signals for direct raw text scan ─────────────────────────────────────
TEXT_SIGNALS = {
    "Working Hours"            : ["working hours", "9:30", "10:00", "monday to friday", "office hours"],
    "Leave Policy"             : ["paid leave", "casual leave", "annual leave", "sick leave"],
    "Salary and Compensation"  : ["ctc", "₹", "cost to company", "per annum", "lakh"],
    "Probation Period"         : ["probation period", "probationary", "six-month probation"],
    "Termination Clause"       : ["terminate", "termination", "either party may", "days written notice"],
    "Notice Period"            : ["days notice", "days written notice", "notice period"],
    "Confidentiality Clause"   : ["confidential", "non-disclosure", "strictly protected"],
    "Provident Fund Clause"    : ["provident fund", "pf ", "esic", "health insurance"],
    "Role and Designation"     : ["position of", "designation", "role of", "joining date"],
    "Joining Date"             : ["joining date", "joining on", "will join on"],
    "IP Assignment Clause"     : ["intellectual property", "ip rights", "work product", "inventions"],
    "Non-Compete Clause"       : ["non-compete", "not compete", "competitor"],
    "POSH Compliance Clause"   : ["posh", "sexual harassment", "internal committee", "icc"],
    "DPDP Compliance Clause"   : ["personal data", "data protection", "dpdp", "privacy policy"],
    "Code of Conduct Clause"   : ["code of conduct", "employee conduct", "workplace policy"],
}

# ── RAG retrieval keywords per clause type — corporate acts only ───────────────
CLAUSE_ACT_RELEVANCE = {
    "Non-Compete Clause"        : ["contract act"],
    "Non-Solicitation Clause"   : ["contract act"],
    "IP Assignment Clause"      : ["copyright", "intellectual property", "it act"],
    "Dispute Resolution Clause" : ["arbitration", "conciliation"],
    "Governing Law Clause"      : ["civil procedure", "contract act"],
    "Termination Clause"        : ["contract act", "shops", "code on wages"],
    "Notice Period"             : ["contract act", "shops"],
    "Confidentiality Clause"    : ["contract act", "information technology", "dpdp"],
    "Leave Policy"              : ["shops", "maternity", "code on wages"],
    "Provident Fund Clause"     : ["provident fund", "epf"],
    "Gratuity Clause"           : ["gratuity"],
    "Maternity Benefit Clause"  : ["maternity"],
    "POSH Compliance Clause"    : ["sexual harassment", "posh"],
    "Salary and Compensation"   : ["code on wages", "payment of wages"],
    "ESOP / Stock Vesting Status": ["companies act", "sebi"],
    "DPDP Compliance Clause"    : ["dpdp", "information technology", "personal data"],
    "Code of Conduct Clause"    : ["companies act", "shops"],
    "Severance Pay"             : ["contract act", "gratuity", "code on wages"],
    "Release of Claims"         : ["contract act"],
    "Independent Contractor Clause": ["contract act", "code on wages"],
}


def _get_rag_context(clause_name: str) -> tuple:
    query   = f"{clause_name} Indian corporate employment law"
    results = hybrid_search(query, top_k=3, min_score=0.20)

    keywords = CLAUSE_ACT_RELEVANCE.get(clause_name, [])
    if keywords:
        relevant = [
            r for r in results
            if any(
                kw in r.get("act", "").lower() or kw in r.get("text", "").lower()
                for kw in keywords
            )
        ]
        results = relevant if relevant else results

    if not results:
        return [], ""

    context = "\n\n".join([
        f"[{r.get('act','')} §{r.get('section_number','')}]: {r['text'][:250]}"
        for r in results
    ])
    return results, context


def _analyze_single_missing(clause_name: str, doc_type: str) -> dict:
    rag_results, rag_context = _get_rag_context(clause_name)

    if not rag_context:
        rag_context = "No specific section found in knowledge base — "  \
                      "provide best known Indian corporate law context."

    prompt = MISSING_CLAUSE_PROMPT.format(
        doc_type    = doc_type.replace("_", " ").title(),
        clause_name = clause_name,
        rag_context = rag_context
    )

    try:
        raw    = call_llm(prompt, max_tokens=250)
        result = extract_json_object(raw)

        reason = result.get("reason", "").strip()
        act    = result.get("act", "").strip()
        risk   = result.get("risk", "").strip()

        full_reason = reason
        if act and act.lower() not in ("not specified", "not mentioned", "none", ""):
            full_reason += f" [{act}]"

        return {"clause": clause_name, "reason": full_reason, "act": act, "risk": risk}

    except Exception:
        fallback_act = rag_results[0].get("act", "") if rag_results else ""
        return {
            "clause": clause_name,
            "reason": f"Required for corporate legal completeness."
                      f"{' See: ' + fallback_act if fallback_act else ''}",
            "act"   : fallback_act,
            "risk"  : ""
        }


def find_missing_clauses(
    detected_types : list,
    doc_type       : str,
    raw_text       : str = ""
) -> list:
    required       = REQUIRED_CLAUSES.get(doc_type, [])
    detected_lower = [d.lower() for d in detected_types]
    raw_lower      = raw_text.lower()

    missing_names = []
    for req in required:
        req_words   = set(req.lower().replace(" clause", "").split())
        is_detected = False

        for det in detected_lower:
            det_words = set(det.replace(" clause", "").split())
            if req_words and len(req_words & det_words) / len(req_words) >= 0.5:
                is_detected = True
                break

        if not is_detected and raw_lower and req in TEXT_SIGNALS:
            if any(sig in raw_lower for sig in TEXT_SIGNALS[req]):
                is_detected = True

        if not is_detected:
            missing_names.append(req)

    if not missing_names:
        return []

    print(f"        → {len(missing_names)} missing clauses — querying Mistral + RAG...")

    results = []
    for i, clause_name in enumerate(missing_names, 1):
        print(f"        [{i}/{len(missing_names)}] Analyzing: {clause_name}")
        results.append(_analyze_single_missing(clause_name, doc_type))

    return results
