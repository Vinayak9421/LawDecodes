# # import sys, os, json, re
# # sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

# # from DOCUMENT_CHECK.utils.llm_client      import call_llm, extract_json_object
# # from DOCUMENT_CHECK.prompts.templates     import COMPLIANCE_CHECK_PROMPT
# # from DOCUMENT_CHECK.schemas.clause_schema import Clause, ClauseStatus
# # from DOCUMENT_CHECK.schemas.document_types import HIGH_RISK_CLAUSES, NON_COMPLIANT_SIGNALS

# # # ── Retriever imported ONCE at module level — fixes SentenceTransformer 9x reload ──
# # from src.retriever import hybrid_search

# # def _pre_check_signals(text: str) -> tuple:
# #     lower = text.lower()
# #     for signal in NON_COMPLIANT_SIGNALS:
# #         if signal in lower:
# #             return False, f"Contains non-compliant language: '{signal}'"
# #     return True, None

# # def check_clause_compliance(clause: Clause) -> Clause:
# #     clause_type = clause.clause_type or "General Clause"

# #     # Skip noise: address blocks, signature lines, short fragments
# #     if clause_type == "General Clause" and len(clause.text.split()) < 15:
# #         clause.status = ClauseStatus.INFERRED
# #         return clause

# #     # Fast pre-check — catch obvious non-compliance without LLM
# #     pre_ok, pre_reason = _pre_check_signals(clause.text)
# #     if not pre_ok:
# #         clause.status = ClauseStatus.NON_COMPLIANT
# #         clause.reason = pre_reason
# #         _enrich_with_rag(clause)
# #         return clause

# #     # Low-risk + heading present + no signals → mark valid, skip LLM
# #     if clause_type not in HIGH_RISK_CLAUSES and not clause.is_inferred:
# #         clause.status = ClauseStatus.VALID
# #         return clause

# #     # High-risk OR inferred → RAG lookup + Mistral compliance check
# #     _enrich_with_rag(clause)

# #     # Preserve ⚠ annotation for inferred clauses even if compliant
# #     if clause.is_inferred and clause.status == ClauseStatus.VALID:
# #         clause.status = ClauseStatus.INFERRED

# #     return clause

# # def _enrich_with_rag(clause: Clause):
# #     query       = f"{clause.clause_type} {clause.text[:150]}"
# #     rag_results = hybrid_search(query, top_k=3, min_score=0.25)

# #     if not rag_results:
# #         clause.status = ClauseStatus.INFERRED if clause.is_inferred else ClauseStatus.VALID
# #         clause.reason = "No directly applicable law found in knowledge base"
# #         return

# #     rag_context = "\n\n".join([
# #         f"[{r.get('act', '')} §{r.get('section_number', '')}]: {r['text'][:300]}"
# #         for r in rag_results
# #     ])

# #     prompt = COMPLIANCE_CHECK_PROMPT.format(
# #         clause_type = clause.clause_type,
# #         clause_text = clause.text[:400],
# #         rag_context = rag_context
# #     )

# #     try:
# #         raw    = call_llm(prompt, max_tokens=200)
# #         result = extract_json_object(raw)

# #         is_compliant        = result.get("is_compliant", True)
# #         clause.reason       = result.get("reason", "")
# #         clause.relevant_act = result.get("relevant_act", "")

# #         if is_compliant:
# #             clause.status = ClauseStatus.INFERRED if clause.is_inferred else ClauseStatus.VALID
# #         else:
# #             clause.status = ClauseStatus.NON_COMPLIANT

# #     except Exception:
# #         # Safe fallback — don't penalize clause for LLM parse failure
# #         clause.status = ClauseStatus.INFERRED if clause.is_inferred else ClauseStatus.VALID

# # def run_compliance_checks(clauses: list) -> list:
# #     return [check_clause_compliance(c) for c in clauses]


# # ── Advisory Compliance Checker — Corporate Sector ────────────────────────────
# # Relevant acts for corporate/white-collar employees:
# #   Indian Contract Act 1872        — governs all employment contracts
# #   Code on Wages 2019              — salary, wages, all employees
# #   Shops & Establishments Act      — offices, IT companies (state-specific)
# #   EPF Act 1952                    — provident fund
# #   Payment of Gratuity Act 1972    — gratuity after 5 years
# #   Maternity Benefit Act 1961      — all establishments 10+ employees
# #   POSH Act 2013                   — all corporate workplaces
# #   DPDP Act 2023                   — data privacy in NDAs/confidentiality
# #   IT Act 2000                     — digital confidentiality, IP
# #   Companies Act 2013              — director/officer level agreements
# #
# # NOT used: IDA §25F (workman-specific), Factories Act §59 (factory-specific)
# # ─────────────────────────────────────────────────────────────────────────────
# # import sys, os, re
# # sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

# # from DOCUMENT_CHECK.utils.llm_client      import call_llm, extract_json_object
# # from DOCUMENT_CHECK.utils.nli_checker     import check_nli_compliance
# # from DOCUMENT_CHECK.schemas.clause_schema import Clause, ClauseStatus
# # from DOCUMENT_CHECK.schemas.document_types import HIGH_RISK_CLAUSES, DEFINITIVE_VIOLATIONS

# # from src.retriever import hybrid_search   # shared read-only singleton

# # # ── Acts relevant per clause type — CORPORATE ONLY ────────────────────────────
# # CLAUSE_ACT_RELEVANCE = {
# #     "Termination Clause"        : ["contract act", "shops", "establishments", "code on wages"],
# #     "Notice Period"             : ["contract act", "shops", "establishments"],
# #     "Probation Period"          : ["shops", "establishments", "contract act"],
# #     "Confidentiality Clause"    : ["contract act", "information technology", "dpdp", "trade secret"],
# #     "Salary and Compensation"   : ["code on wages", "payment of wages", "minimum wages"],
# #     "Leave Policy"              : ["shops", "establishments", "maternity", "code on wages"],
# #     "Working Hours"             : ["shops", "establishments", "code on wages"],
# #     "Non-Compete Clause"        : ["contract act", "restraint", "trade"],
# #     "Non-Solicitation Clause"   : ["contract act", "restraint"],
# #     "IP Assignment Clause"      : ["copyright", "intellectual property", "patents", "it act"],
# #     "Dispute Resolution Clause" : ["arbitration", "conciliation", "contract act"],
# #     "Governing Law Clause"      : ["civil procedure", "contract act", "jurisdiction"],
# #     "Provident Fund Clause"     : ["provident fund", "epf"],
# #     "Maternity Benefit Clause"  : ["maternity benefit act"],
# #     "Gratuity Clause"           : ["gratuity", "payment of gratuity"],
# #     "POSH Compliance Clause"    : ["sexual harassment", "posh", "workplace"],
# #     "Code of Conduct Clause"    : ["companies act", "shops", "establishments"],
# #     "Severance Pay"             : ["contract act", "gratuity", "code on wages"],
# #     "Release of Claims"         : ["contract act"],
# #     "ESOP / Stock Vesting Status": ["companies act", "sebi"],
# #     "Independent Contractor Clause": ["contract act", "code on wages"],
# #     "DPDP Compliance Clause"    : ["dpdp", "information technology", "personal data"],
# # }

# # ADVISORY_PROMPT = """You are an Indian corporate labour law advisor helping \
# # a corporate employee or HR professional understand their employment document.

# # Clause Type : {clause_type}
# # Clause Text : \"\"\"{clause_text}\"\"\"

# # Relevant Indian Legal Context from Knowledge Base:
# # \"\"\"{rag_context}\"\"\"

# # NLI Analysis: {nli_result}

# # YOUR ROLE — follow strictly:
# # 1. You advise corporate employees and HR teams — not factory workers or unions.
# # 2. If the clause is legally acceptable for a corporate context → confirm it \
# # with the relevant act.
# # 3. If Indian law is SILENT on the specific detail (exact notice days, exact \
# # salary amount, exact wording) → say so clearly. Silence does NOT make the clause wrong.
# # 4. If the clause could be strengthened for corporate protection → suggest what to add.
# # 5. Reference only acts applicable to corporate/white-collar employees \
# # (ICA, Code on Wages, Shops Act, EPF, Gratuity Act, Maternity Act, POSH, DPDP, IT Act, Companies Act).
# # 6. Do NOT reference IDA workman provisions or Factories Act unless the document \
# # explicitly involves factory workers.
# # 7. Keep advice to 2 sentences maximum. Be specific and practical.

# # Return ONLY valid JSON:
# # {{
# #   "advice"         : "Helpful 1-2 sentence advice referencing applicable Indian corporate law",
# #   "law_says"       : "One sentence: what the relevant act actually says on this topic",
# #   "act_section"    : "Act name §section if applicable, else empty string",
# #   "needs_attention": false
# # }}

# # needs_attention = true ONLY if the clause needs rewriting to reduce legal risk.
# # needs_attention = false if clause is acceptable as-is (even if improvable).

# # JSON only. No extra text."""


# # def _layer2_rag_context(clause: Clause) -> tuple:
# #     """Retrieve relevant corporate Indian law sections."""
# #     keywords = CLAUSE_ACT_RELEVANCE.get(clause.clause_type or "", [])
# #     if not keywords:
# #         return [], ""

# #     query   = f"{clause.clause_type} corporate employment Indian law {clause.text[:80]}"
# #     results = hybrid_search(query, top_k=3, min_score=0.28)

# #     relevant = [
# #         r for r in results
# #         if any(
# #             kw in r.get("act", "").lower() or kw in r.get("text", "").lower()
# #             for kw in keywords
# #         )
# #     ]
# #     if not relevant:
# #         return [], ""

# #     context = "\n\n".join([
# #         f"[{r.get('act','')} §{r.get('section_number','')}]: {r['text'][:250]}"
# #         for r in relevant
# #     ])
# #     return relevant, context


# # def _layer4_advisory(clause: Clause, rag_context: str, nli_result: str) -> dict:
# #     """Mistral generates ADVICE. Cannot make compliance decisions."""
# #     if not rag_context:
# #         return {
# #             "advice"         : "No specific Indian corporate law provision found "
# #                                "— clause is acceptable as drafted.",
# #             "law_says"       : "",
# #             "act_section"    : "",
# #             "needs_attention": False
# #         }

# #     prompt = ADVISORY_PROMPT.format(
# #         clause_type = clause.clause_type,
# #         clause_text = clause.text[:400],
# #         rag_context = rag_context,
# #         nli_result  = nli_result or "No contradiction detected — clause appears acceptable"
# #     )

# #     try:
# #         raw    = call_llm(prompt, max_tokens=250)
# #         result = extract_json_object(raw)
# #         return {
# #             "advice"         : result.get("advice", "").strip(),
# #             "law_says"       : result.get("law_says", "").strip(),
# #             "act_section"    : result.get("act_section", "").strip(),
# #             "needs_attention": bool(result.get("needs_attention", False))
# #         }
# #     except Exception:
# #         return {
# #             "advice"         : "Clause appears acceptable — verify with a legal professional.",
# #             "law_says"       : "",
# #             "act_section"    : "",
# #             "needs_attention": False
# #         }


# # def check_clause_compliance(clause: Clause) -> Clause:
# #     clause_type = clause.clause_type or "General Clause"

# #     # Skip noise blocks
# #     if clause_type == "General Clause" and len(clause.text.split()) < 15:
# #         clause.status = ClauseStatus.INFERRED
# #         return clause

# #     # ── LAYER 1: Hard violation regex ─────────────────────────────────────────
# #     for pattern, reason, act in DEFINITIVE_VIOLATIONS.get(clause_type, []):
# #         if re.search(pattern, clause.text.lower()):
# #             clause.status       = ClauseStatus.NON_COMPLIANT
# #             clause.reason       = reason
# #             clause.relevant_act = act
# #             clause.advice       = (
# #                 f"This clause must be rewritten — it explicitly violates {act}. "
# #                 f"Consult a corporate lawyer to redraft."
# #             )
# #             return clause   # Hard stop

# #     # ── LAYER 2: RAG — retrieve relevant corporate Indian law ──────────────────
# #     rag_results, rag_context = _layer2_rag_context(clause)

# #     # ── LAYER 3: NLI contradiction check (high-risk only) ─────────────────────
# #     nli_contradiction, nli_reason = False, ""
# #     if clause_type in HIGH_RISK_CLAUSES and rag_results:
# #         nli_contradiction, nli_reason = check_nli_compliance(clause_type, clause.text)

# #     if nli_contradiction:
# #         advisory            = _layer4_advisory(clause, rag_context, nli_reason)
# #         clause.status       = ClauseStatus.NON_COMPLIANT
# #         clause.reason       = nli_reason
# #         clause.advice       = advisory["advice"]
# #         clause.relevant_act = advisory["act_section"]
# #         clause.law_says     = advisory["law_says"]
# #         return clause

# #     # ── LAYER 4: Advisory — Mistral explains and advises ──────────────────────
# #     advisory            = _layer4_advisory(clause, rag_context, "")
# #     clause.advice       = advisory["advice"]
# #     clause.relevant_act = advisory["act_section"]
# #     clause.law_says     = advisory["law_says"]

# #     if advisory["needs_attention"]:
# #         clause.status = ClauseStatus.ADVISORY
# #     else:
# #         clause.status = ClauseStatus.INFERRED if clause.is_inferred else ClauseStatus.VALID

# #     return clause


# # def run_compliance_checks(clauses: list) -> list:
# #     return [check_clause_compliance(c) for c in clauses]


# """
# DOCUMENT_CHECK/compliance_checker/checker.py
# Corporate Sector Compliance Checker — LawDecodes
# Layer 1 : Regex definitive violations
# Layer 2 : RAG context retrieval (hybrid search)
# Layer 3 : NLI contradiction check
# Layer 4 : Mistral advisory generation
# """

# from __future__ import annotations

# import logging
# import re
# from typing import Optional

# import requests

# from DOCUMENT_CHECK.schemas.document_types import (
#     DEFINITIVE_VIOLATIONS,
#     HIGH_RISK_CLAUSES,
# )
# from DOCUMENT_CHECK.utils.nli_checker import (
#     check_nli_compliance,
#     LEGAL_REQUIREMENTS,
# )
# from DOCUMENT_CHECK.utils.nli_checker import check_nli_compliance
# from src.retriever import hybrid_search

# logger = logging.getLogger(__name__)

# # ── Mistral (Ollama) config ────────────────────────────────────────────────────
# OLLAMA_URL    = "http://localhost:11434/api/chat"
# MISTRAL_MODEL = "mistral"

# # ── Acts that are irrelevant for corporate/white-collar clause types ───────────
# CORPORATE_ONLY_CLAUSES = {
#     "Confidentiality Clause",
#     "Non-Compete Clause",
#     "Non-Solicitation Clause",
#     "IP Assignment Clause",
#     "ESOP Agreement",
#     "Consulting Agreement",
#     "Severance Agreement",
#     "Release of Claims",
#     "Dispute Resolution Clause",
#     "Governing Law Clause",
# }

# # Sources to exclude from RAG results for corporate-only clauses
# IDA_EXCLUSION_KEYWORDS = [
#     "industrial disputes act",
#     "conciliation officer",
#     "labour court",
#     "tribunal",
#     "workman",
#     "retrenchment",
#     "standing orders",
# ]

# # Signals that Mistral's advisory says the clause is acceptable
# ACCEPTABLE_SIGNALS = [
#     "is acceptable",
#     "clause is acceptable",
#     "acceptable as drafted",
#     "acceptable for corporate",
#     "no specific indian corporate law provision found",
#     "no violation",
#     "compliant",
#     "not a violation",
# ]

# # Fallback act references for missing clause analysis
# FALLBACK_ACTS: dict[str, str] = {
#     "Governing Law Clause"      : "Indian Contract Act 1872 / Code of Civil Procedure 1908 §20",
#     "Code of Conduct Clause"    : "Companies Act 2013 §166 / SEBI LODR Regulations 2015",
#     "IP Assignment Clause"      : "Copyright Act 1957 §17 / Patents Act 1970 §6",
#     "Dispute Resolution Clause" : "Arbitration and Conciliation Act 1996 §7",
#     "Non-Compete Clause"        : "Indian Contract Act 1872 §27",
#     "Non-Solicitation Clause"   : "Indian Contract Act 1872 §27",
#     "POSH Compliance Clause"    : "Sexual Harassment of Women at Workplace Act 2013 §4",
#     "Maternity Benefit Clause"  : "Maternity Benefit Act 1961 §5",
#     "Gratuity Clause"           : "Payment of Gratuity Act 1972 §4",
#     "Provident Fund Clause"     : "Employees Provident Funds Act 1952 §6",
#     "Salary and Compensation"   : "Code on Wages 2019 §17",
#     "Leave Policy"              : "Shops & Establishments Act (State-specific)",
#     "Termination Clause"        : "Indian Contract Act 1872 §73",
#     "Confidentiality Clause"    : "Indian Contract Act 1872 §27",
#     "Severance Pay"             : "Payment of Gratuity Act 1972 / Indian Contract Act 1872",
# }


# # ─────────────────────────────────────────────────────────────────────────────
# # HELPERS
# # ─────────────────────────────────────────────────────────────────────────────

# def _mistral_said_acceptable(legal_note: str) -> bool:
#     """Returns True if Mistral's advisory explicitly says the clause is acceptable."""
#     if not legal_note:
#         return False
#     note_lower = legal_note.lower()
#     return any(signal in note_lower for signal in ACCEPTABLE_SIGNALS)


# def _call_mistral(prompt: str, temperature: float = 0.1) -> str:
#     """Call local Mistral via Ollama. Returns response text or empty string."""
#     try:
#         resp = requests.post(
#             OLLAMA_URL,
#             json={
#                 "model"   : MISTRAL_MODEL,
#                 "messages": [{"role": "user", "content": prompt}],
#                 "stream"  : False,
#                 "options" : {"temperature": temperature},
#             },
#             timeout=120,
#         )
#         resp.raise_for_status()
#         return resp.json()["message"]["content"].strip()
#     except Exception as e:
#         logger.warning(f"Mistral call failed: {e}")
#         return ""


# def _validate_missing_clause_response(parsed: dict, clause_type: str) -> dict:
#     """
#     Ensure no truncated or incorrect fields from Mistral missing-clause analysis.
#     Applies fallback act citations for known clause types.
#     """
#     act = parsed.get("act", "")

#     # Detect truncated act field: too short, ends mid-word, or known wrong references
#     is_truncated = (
#         len(act) < 10
#         or act.rstrip().endswith(("The ", "Act ", "India", "The I", "Industri"))
#         or act.lower().startswith("industrial employment")  # wrong act for corporate
#     )

#     if is_truncated and clause_type in FALLBACK_ACTS:
#         parsed["act"] = FALLBACK_ACTS[clause_type]

#     # Validate reason and risk are not empty or truncated
#     for field in ("reason", "risk"):
#         val = parsed.get(field, "")
#         if not val or len(val) < 20 or val.lower().startswith("required for"):
#             if field == "reason":
#                 parsed["reason"] = (
#                     f"{clause_type} is important for corporate employment contracts "
#                     f"in India to protect both employer and employee interests."
#                 )
#             else:
#                 parsed["risk"] = (
#                     f"Absence of {clause_type} may expose both parties to legal "
#                     f"disputes and leave obligations undefined."
#                 )

#     return parsed


# # ─────────────────────────────────────────────────────────────────────────────
# # LAYER 1 — REGEX DEFINITIVE VIOLATIONS
# # ─────────────────────────────────────────────────────────────────────────────

# def _layer1_regex_check(clause: dict) -> list[dict]:
#     """
#     Scan clause text for definitive violations using compiled regex patterns.
#     Returns list of violation dicts — empty list means no violations found.
#     """
#     clause_type = clause.get("clause_type", "")
#     text        = clause.get("text", "").lower()
#     violations  = []

#     patterns = DEFINITIVE_VIOLATIONS.get(clause_type, [])
#     for (pattern, reason, act_citation) in patterns:
#         if re.search(pattern, text, re.IGNORECASE):
#             violations.append({
#                 "pattern"     : pattern,
#                 "reason"      : reason,
#                 "act_citation": act_citation,
#                 "layer"       : "regex",
#             })

#     return violations


# # ─────────────────────────────────────────────────────────────────────────────
# # LAYER 2 — RAG CONTEXT RETRIEVAL
# # ─────────────────────────────────────────────────────────────────────────────

# def _layer2_rag_context(clause: dict) -> tuple[list[dict], str]:
#     """
#     Retrieve relevant legal context using hybrid search (semantic + BM25).
#     Filters out IDA and factory-law results for corporate-only clause types.
#     Returns (results_list, combined_context_string).
#     """
#     clause_type = clause.get("clause_type", "")
#     text        = clause.get("text", "")

#     query   = f"{clause_type}: {text[:300]}"
#     results = hybrid_search(query, top_k=3, min_score=0.28)

#     # ── Filter out IDA / factory-law chunks for corporate-only clauses ─────────
#     if clause_type in CORPORATE_ONLY_CLAUSES:
#         filtered = []
#         for r in results:
#             chunk_text   = r.get("text", "").lower()
#             chunk_source = r.get("source", "").lower()
#             combined     = chunk_text + " " + chunk_source

#             is_ida = any(kw in combined for kw in IDA_EXCLUSION_KEYWORDS)
#             if not is_ida:
#                 filtered.append(r)

#         results = filtered if filtered else results  # fallback if all filtered

#     # ── Build context string ───────────────────────────────────────────────────
#     context_parts = []
#     for r in results:
#         source = r.get("source", "Unknown")
#         text_  = r.get("text", "").strip()
#         score  = r.get("semantic_score", 0.0)
#         context_parts.append(f"[Source: {source} | Score: {score:.3f}]\n{text_}")

#     rag_context = "\n\n".join(context_parts) if context_parts else ""
#     return results, rag_context


# # ─────────────────────────────────────────────────────────────────────────────
# # LAYER 3 — NLI CONTRADICTION CHECK
# # ─────────────────────────────────────────────────────────────────────────────

# def _layer3_nli_check(clause: dict) -> tuple[bool, Optional[str]]:
#     """
#     Run NLI contradiction check against known legal requirements.
#     Returns (is_compliant, reason_if_not).
#     """
#     clause_type = clause.get("clause_type", "")
#     text        = clause.get("text", "")

#     if clause_type not in LEGAL_REQUIREMENTS:
#         return True, None

#     is_compliant, reason = check_nli_compliance(clause_type, text)
#     return is_compliant, reason


# # ─────────────────────────────────────────────────────────────────────────────
# # LAYER 4 — MISTRAL ADVISORY
# # ─────────────────────────────────────────────────────────────────────────────

# def _layer4_mistral_advisory(clause: dict, rag_context: str) -> tuple[str, str]:
#     """
#     Generate Mistral advisory for a detected clause.
#     Returns (legal_note, law_says).
#     """
#     clause_type = clause.get("clause_type", "")
#     text        = clause.get("text", "")

#     rag_section = (
#         f"\n\nRelevant legal context from knowledge base:\n{rag_context}"
#         if rag_context
#         else ""
#     )

#     prompt = f"""You are a senior Indian corporate employment law expert.
# Analyse this clause from a corporate employment contract:

# Clause Type : {clause_type}
# Clause Text : {text}
# {rag_section}

# IMPORTANT CONTEXT:
# - This contract is for CORPORATE / WHITE-COLLAR employees in India.
# - Do NOT cite the Industrial Disputes Act (IDA) for corporate employment clauses.
# - IDA applies to factory "workmen" — NOT to office/IT/corporate employees.
# - For corporate employment, the relevant acts are:
#   Indian Contract Act 1872, Code on Wages 2019, Shops & Establishments Act,
#   EPF Act 1952, Gratuity Act 1972, Maternity Benefit Act 1961, POSH Act 2013,
#   DPDP Act 2023, Companies Act 2013, Arbitration Act 1996.

# Respond ONLY in this exact JSON format:
# {{
#   "legal_note": "<One concise sentence: is the clause acceptable, risky, or problematic for corporate employees?>",
#   "law_says"  : "<Cite the specific act and section that applies. If no specific provision, say 'No specific provision — clause is governed by Indian Contract Act 1872 general principles.'>"
# }}"""

#     response = _call_mistral(prompt)

#     # Parse JSON response
#     try:
#         import json
#         # Extract JSON block if wrapped in markdown
#         json_match = re.search(r'\{.*\}', response, re.DOTALL)
#         if json_match:
#             parsed     = json.loads(json_match.group())
#             legal_note = parsed.get("legal_note", "").strip()
#             law_says   = parsed.get("law_says",   "").strip()
#             return legal_note, law_says
#     except Exception:
#         pass

#     # Fallback: return raw response as legal_note
#     return response[:300] if response else "No advisory generated.", ""


# # ─────────────────────────────────────────────────────────────────────────────
# # MAIN CLAUSE COMPLIANCE CHECKER
# # ─────────────────────────────────────────────────────────────────────────────

# def check_clause_compliance(clause: dict) -> dict:
#     """
#     Run all 4 compliance layers on a single clause.

#     Status resolution (priority order):
#       ❌ violation      → Layer 1 regex hit (hard violation, no override)
#       ⚠  warning        → Layer 3 NLI contradiction OR inferred clause
#       ✔  valid          → All layers pass, explicit heading detected
#       ✔  valid_inferred → All layers pass, heading was inferred
#     """
#     clause = clause.copy()
#     clause.setdefault("violations",     [])
#     clause.setdefault("rag_results",    [])
#     clause.setdefault("rag_context",    "")
#     clause.setdefault("legal_note",     "")
#     clause.setdefault("law_says",       "")
#     clause.setdefault("act_citation",   "")
#     clause.setdefault("nli_passed",     True)
#     clause.setdefault("nli_reason",     None)
#     clause.setdefault("status",         "valid")
#     clause.setdefault("override_reason","")

#     clause_type = clause.get("clause_type", "Unknown")
#     is_inferred = clause.get("is_inferred", False)
#     is_high_risk = clause_type in HIGH_RISK_CLAUSES

#     # ── Layer 1: Regex ─────────────────────────────────────────────────────────
#     regex_violations = _layer1_regex_check(clause)
#     if regex_violations:
#         clause["violations"]   = regex_violations
#         clause["act_citation"] = regex_violations[0]["act_citation"]
#         clause["status"]       = "violation"
#         # Still run layers 2+4 for advisory context — skip for speed if not high-risk
#         if not is_high_risk:
#             return clause

#     # ── Layer 2: RAG ──────────────────────────────────────────────────────────
#     rag_results, rag_context = _layer2_rag_context(clause)
#     clause["rag_results"] = rag_results
#     clause["rag_context"] = rag_context

#     # ── Layer 3: NLI ──────────────────────────────────────────────────────────
#     nli_passed, nli_reason = _layer3_nli_check(clause)
#     clause["nli_passed"] = nli_passed
#     clause["nli_reason"] = nli_reason

#     if not nli_passed and clause["status"] != "violation":
#         clause["status"] = "warning"

#     # ── Layer 4: Mistral Advisory ─────────────────────────────────────────────
#     legal_note, law_says = _layer4_mistral_advisory(clause, rag_context)
#     clause["legal_note"] = legal_note
#     clause["law_says"]   = law_says

#     # ── Final status resolution ────────────────────────────────────────────────
#     # Rule 1: If Mistral says "acceptable" but NLI flagged warning → downgrade to valid
#     if clause["status"] == "warning" and _mistral_said_acceptable(legal_note):
#         if is_inferred:
#             clause["status"] = "valid_inferred"
#         else:
#             clause["status"] = "valid"
#         clause["override_reason"] = (
#             "Mistral advisory confirmed clause is acceptable — NLI flag resolved"
#         )

#     # Rule 2: If Mistral says "acceptable" but regex flagged violation → keep violation
#     # (regex is deterministic — Mistral cannot override a hard regex hit)
#     elif clause["status"] == "violation" and _mistral_said_acceptable(legal_note):
#         clause["override_reason"] = (
#             "Note: Mistral advisory says acceptable but regex detected "
#             "a definitive violation pattern — violation retained"
#         )

#     # Rule 3: Inferred clause that passed all checks → valid_inferred
#     elif clause["status"] == "valid" and is_inferred:
#         clause["status"] = "valid_inferred"

#     return clause


# # ─────────────────────────────────────────────────────────────────────────────
# # BATCH RUNNER
# # ─────────────────────────────────────────────────────────────────────────────

# def run_compliance_checks(clauses: list[dict]) -> list[dict]:
#     """Run compliance check on all detected clauses."""
#     return [check_clause_compliance(c) for c in clauses]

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

    # Layer 1 — Regex
    regex_violations = _layer1_regex_check(clause)
    if regex_violations:
        clause["violations"]   = regex_violations
        clause["act_citation"] = regex_violations[0]["act_citation"]
        clause["status"]       = "violation"
        if not is_high_risk:
            return clause

    # Layer 2 — RAG
    rag_results, rag_context = _layer2_rag_context(clause)
    clause["rag_results"] = rag_results
    clause["rag_context"] = rag_context

    # Layer 3 — NLI
    nli_passed, nli_reason = _layer3_nli_check(clause)
    clause["nli_passed"] = nli_passed
    clause["nli_reason"] = nli_reason

    if not nli_passed and clause["status"] != "violation":
        clause["status"] = "warning"

    # Layer 4 — Mistral
    legal_note, law_says  = _layer4_mistral_advisory(clause, rag_context)
    clause["legal_note"]  = legal_note
    clause["law_says"]    = law_says

    # ── Final status resolution ────────────────────────────────────────────────
    mistral_ok = _mistral_said_acceptable(legal_note)

    if clause["status"] == "warning" and mistral_ok:
        # NLI flagged warning but Mistral says acceptable → resolve to valid
        clause["status"] = "valid_inferred" if is_inferred else "valid"
        clause["override_reason"] = (
            "Mistral advisory confirmed clause is acceptable — NLI flag resolved"
        )

    elif clause["status"] == "violation" and mistral_ok:
        # Regex is deterministic — Mistral cannot override a hard regex hit
        clause["override_reason"] = (
            "Mistral advisory says acceptable but regex detected a "
            "definitive violation pattern — violation retained"
        )

    elif clause["status"] == "valid" and is_inferred:
        # Inferred clause that passed everything → valid_inferred
        clause["status"] = "valid_inferred"

    return clause


# ─────────────────────────────────────────────────────────────────────────────
# BATCH RUNNER
# ─────────────────────────────────────────────────────────────────────────────

def run_compliance_checks(clauses: list[dict]) -> list[dict]:
    return [check_clause_compliance(c) for c in clauses]
