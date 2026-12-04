

import json, re
from services.document_compliance.utils.llm_client       import call_llm, extract_json_array
from services.document_compliance.prompts.templates      import BATCH_CLASSIFY_PROMPT, INFER_CLAUSE_TYPE_PROMPT
from services.document_compliance.schemas.clause_schema  import Clause
from services.document_compliance.utils.normalizer       import normalize_clause_name
from services.document_compliance.schemas.document_types import NON_COMPLIANT_SIGNALS

def batch_classify(clauses: list, doc_type: str) -> list:
    clauses_text = ""
    for i, c in enumerate(clauses):
        heading_note = f"[Heading: {c.original_heading}]" if c.original_heading \
                       else "[No Heading — infer clause type from content]"
        clauses_text += f"\nClause {i}:\n{heading_note}\n{c.text[:350]}\n---"

    prompt = BATCH_CLASSIFY_PROMPT.format(
        doc_type     = doc_type.replace("_", " ").title(),
        clauses_text = clauses_text
    )

    try:
        raw     = call_llm(prompt, max_tokens=800)
        results = extract_json_array(raw)
        matched = 0

        for item in results:
            idx      = item.get("index", -1)
            raw_type = item.get("clause_type", "")
            if 0 <= idx < len(clauses) and raw_type:
                clauses[idx].clause_type = normalize_clause_name(raw_type)
                if clauses[idx].original_heading:
                    clauses[idx].is_inferred = item.get("is_inferred", clauses[idx].is_inferred)
                if raw_type.lower() not in ("general clause", "unknown", ""):
                    matched += 1

        print(f"        → Classified {matched}/{len(clauses)} with specific types (Mistral)")

    except Exception as e:
        print(f"        ⚠ Mistral batch classify failed ({e})")
        print(f"        → Using keyword fallback")
        for c in clauses:
            c.clause_type = _keyword_fallback(c.text)

    for c in clauses:
        if not c.clause_type or c.clause_type == "General Clause":
            kw = _keyword_fallback(c.text)
            c.clause_type = kw if kw != "General Clause" else _infer_single(c.text)

    return clauses

def _infer_single(text: str) -> str:
    try:
        raw = call_llm(INFER_CLAUSE_TYPE_PROMPT.format(text=text[:300]), max_tokens=100)
        raw = re.sub(r"```(?:json)?", "", raw).strip().rstrip("`")
        obj = re.search(r'\{.*\}', raw, re.DOTALL)
        if obj:
            result = json.loads(obj.group())
            return normalize_clause_name(result.get("clause_type", "General Clause"))
    except Exception:
        pass
    return _keyword_fallback(text)

def _keyword_fallback(text: str) -> str:
    lower = text.lower()
    if any(w in lower for w in ["ctc", "₹", "cost to company", "per annum", "lakh", "annual salary", "compensation", "remuneration"]):
        return "Salary and Compensation"
    if any(w in lower for w in ["probation period", "probationary", "six-month probation", "on probation"]):
        return "Probation Period"
    if any(w in lower for w in ["working hours", "9:30", "10:00", "monday to friday", "office hours", "am to"]):
        return "Working Hours"
    if any(w in lower for w in ["paid leave", "casual leave", "annual leave", "sick leave", "earned leave"]):
        return "Leave Policy"
    if any(w in lower for w in ["provident fund", "pf ", "esic", "esi ", "health insurance", "statutory benefits"]):
        return "Provident Fund Clause"
    if any(w in lower for w in ["terminate", "termination", "either party may", "days written notice", "30 days notice", "45 days notice"]):
        return "Termination Clause"
    if any(w in lower for w in ["confidential", "non-disclosure", "proprietary", "trade secret", "strictly protected"]):
        return "Confidentiality Clause"
    if any(w in lower for w in ["non-compete", "not compete", "shall not work", "restrictive covenant"]):
        return "Non-Compete Clause"
    if any(w in lower for w in ["intellectual property", "ip rights", "inventions", "work product"]):
        return "IP Assignment Clause"
    if any(w in lower for w in ["dispute", "arbitration", "mediation", "resolution of"]):
        return "Dispute Resolution Clause"
    if any(w in lower for w in ["governing law", "jurisdiction", "courts of", "subject to laws of"]):
        return "Governing Law Clause"
    if any(w in lower for w in ["position of", "designation", "role of", "joining date", "will be based at", "delighted to offer"]):
        return "Role and Designation"
    if any(w in lower for w in ["maternity", "paternity", "parental leave"]):
        return "Maternity Benefit Clause"
    if any(w in lower for w in ["gratuity", "five years", "5 years service"]):
        return "Gratuity Clause"
    return "General Clause"
