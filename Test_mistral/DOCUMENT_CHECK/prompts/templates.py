# All LLM prompts in one place

BATCH_CLASSIFY_PROMPT = """You are a legal document analyst specializing in Indian employment law.

Below are numbered clauses extracted from a {doc_type} document.
For EACH clause, identify:
1. clause_type: Normalized name (e.g. "Termination Clause", "Salary Clause")
2. is_inferred: true if there was NO explicit heading, false if heading was present
3. risk_level: "high", "medium", or "low" based on legal sensitivity

Return ONLY a valid JSON array, one object per clause:
[
  {{
    "index": 0,
    "clause_type": "Termination Clause",
    "is_inferred": false,
    "risk_level": "high"
  }},
  ...
]

Clauses:
{clauses_text}

JSON array only. No explanation."""


COMPLIANCE_CHECK_PROMPT = """You are a legal compliance expert in Indian labour law.

Clause Type: {clause_type}
Clause Text:
\"\"\"{clause_text}\"\"\"

Relevant Legal Context from Knowledge Base:
\"\"\"{rag_context}\"\"\"

Evaluate if this clause COMPLIES with Indian law.
Return ONLY valid JSON:
{{
  "is_compliant": true or false,
  "reason": "One sentence explanation citing the specific act/section",
  "relevant_act": "Act name and section if applicable"
}}

JSON only. No explanation."""


MISSING_CLAUSE_REASONS_PROMPT = """You are a legal document reviewer.

Document Type: {doc_type}
Missing Clauses: {missing_list}

For each missing clause, give a one-line reason why it is legally important under Indian law.
Return ONLY valid JSON:
{{
  "Termination Clause": "Required under Industrial Disputes Act 1947 Section 25F",
  ...
}}

JSON only."""


INFER_CLAUSE_TYPE_PROMPT = """You are a legal analyst.

The following text has NO heading. Identify what type of legal clause this is.
Return ONLY valid JSON:
{{
  "clause_type": "Confidentiality Clause",
  "confidence": "high"
}}

Text: \"\"\"{text}\"\"\"

JSON only."""
