# import re
# from DOCUMENT_CHECK.schemas.clause_schema import Clause

# HEADING_PATTERNS = [
#     re.compile(r'^(\d+[\.\)]\s+[A-Z][^\n]{3,60})$', re.MULTILINE),
#     re.compile(r'^([A-Z][A-Z\s]{3,50}:)', re.MULTILINE),
#     re.compile(r'^(\*\*[^\*]+\*\*)', re.MULTILINE),
#     re.compile(r'^([A-Z][a-zA-Z\s]{3,50}(?:Clause|Policy|Period|Terms|Agreement))', re.MULTILINE),
#     re.compile(r'^((?:Article|Section|Clause)\s+\d+[^\n]*)', re.MULTILINE),
#     re.compile(r'^(Terms\s+and\s+Conditions)', re.MULTILINE | re.IGNORECASE),
# ]

# SKIP_PATTERNS = [
#     re.compile(r'^\s*(sincerely|regards|yours\s+truly|warm\s+regards|thanking\s+you)', re.IGNORECASE),
#     re.compile(r'^\s*(head\s*[–\-]\s*|hr\s+manager|director|authorized\s+signatory)', re.IGNORECASE),
#     re.compile(r'^\s*(?:mumbai|delhi|bangalore|bengaluru|pune|thane|hyderabad|chennai|kolkata|noida|gurugram),?', re.IGNORECASE),
#     re.compile(r'^\s*(?:date|to|from|cc|bcc|ref)\s*:', re.IGNORECASE),
#     re.compile(r'^\s*\d{1,2}\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)', re.IGNORECASE),
#     re.compile(r'we\s+look\s+forward', re.IGNORECASE),
#     re.compile(r'please\s+feel\s+free\s+to\s+contact', re.IGNORECASE),
#     re.compile(r'^\s*(?:Mr\.|Ms\.|Mrs\.|Dr\.)\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)+\s*$'),
#     re.compile(r'^\s*[A-Z][a-z]+\s+[A-Z][a-z]+\s*$'),
#     re.compile(r'pvt\.\s*ltd|private\s+limited|\bllp\b', re.IGNORECASE),
#     re.compile(r',?\s*india\s*$', re.IGNORECASE),
#     re.compile(r'^\s*subject\s*:', re.IGNORECASE),
# ]

# MULTI_CLAUSE_KEYWORDS = [
#     "probation", "working hours", "paid leave", "provident fund",
#     "health insurance", "confidential", "terminate", "notice period",
#     "non-compete", "intellectual property", "gratuity", "esic"
# ]

# def _should_skip(text: str) -> bool:
#     stripped = text.strip()
#     # Skip very short fragments
#     if len(stripped.split()) < 5:
#         return True
#     for pat in SKIP_PATTERNS:
#         if pat.search(stripped):
#             return True
#     return False

# def has_heading(text: str) -> tuple:
#     for pattern in HEADING_PATTERNS:
#         match = pattern.search(text.strip())
#         if match:
#             return True, match.group(1).strip().strip("*:").strip()
#     return False, None

# def _split_compound_block(text: str) -> list:
#     """
#     Splits a multi-clause paragraph into individual clause sentences.
#     e.g. "You will undergo probation. Working hours are 9:30. Paid leave..."
#     """
#     sentences = re.split(r'(?<=[.!?])\s+', text.strip())
#     if len(sentences) <= 1:
#         return [text]

#     grouped, current = [], ""
#     for sent in sentences:
#         sent  = sent.strip()
#         if not sent:
#             continue
#         lower = sent.lower()
#         is_new_clause = any(kw in lower for kw in MULTI_CLAUSE_KEYWORDS)
#         if is_new_clause and current.strip():
#             grouped.append(current.strip())
#             current = sent
#         else:
#             current = (current + " " + sent).strip()
#     if current.strip():
#         grouped.append(current.strip())

#     return grouped if len(grouped) > 1 else [text]

# def split_into_clauses(raw_text: str) -> list:
#     # Try double-newline split first
#     paragraphs = re.split(r'\n\s*\n', raw_text)

#     # ── Fallback: if Gemini used single newlines, split on those ──────────────
#     if len(paragraphs) <= 2:
#         paragraphs = raw_text.splitlines()

#     clauses = []
#     for block in paragraphs:
#         block = block.strip()
#         if not block or _should_skip(block):
#             continue

#         found_heading, heading_text = has_heading(block)
#         body = block.replace(heading_text, "", 1).strip().lstrip(":").strip() \
#                if found_heading and heading_text else block

#         if not body:
#             body = block

#         lower_body  = body.lower()
#         multi_count = sum(1 for kw in MULTI_CLAUSE_KEYWORDS if kw in lower_body)

#         if multi_count >= 2:
#             sub_clauses = _split_compound_block(body)
#             for sub in sub_clauses:
#                 if len(sub.split()) < 5:
#                     continue
#                 clauses.append(Clause(
#                     original_heading = None,
#                     text             = sub,
#                     is_inferred      = True
#                 ))
#         else:
#             clauses.append(Clause(
#                 original_heading = heading_text if found_heading else None,
#                 text             = body,
#                 is_inferred      = not found_heading
#             ))

#     return clauses


# def detect_from_sections(sections: list) -> list:
#     """
#     Input: list of dicts with 'section_title' and 'text' keys
#     (matches format from existing extraction pipeline)
#     """
#     clauses = []
#     for sec in sections:
#         heading = sec.get("section_title") or sec.get("title")
#         text    = sec.get("text") or sec.get("content", "")
#         if not text.strip():
#             continue
#         has_h = bool(heading and heading.strip() and heading.lower() != "untitled")
#         clauses.append(Clause(
#             original_heading = heading if has_h else None,
#             text             = text.strip(),
#             is_inferred      = not has_h
#         ))
#     return clauses


import re
from DOCUMENT_CHECK.schemas.clause_schema import Clause

HEADING_PATTERNS = [
    re.compile(r'^(\d+[\.\)]\s+[A-Z][^\n]{3,60})$',                    re.MULTILINE),
    re.compile(r'^([A-Z][A-Z\s]{3,50}:)',                               re.MULTILINE),
    re.compile(r'^(\*\*[^\*]+\*\*)',                                    re.MULTILINE),
    re.compile(r'^([A-Z][a-zA-Z\s]{3,50}(?:Clause|Policy|Period|Terms|Agreement))', re.MULTILINE),
    re.compile(r'^((?:Article|Section|Clause)\s+\d+[^\n]*)',            re.MULTILINE),
    re.compile(r'^(Terms\s+and\s+Conditions)',                          re.MULTILINE | re.IGNORECASE),
]

SKIP_PATTERNS = [
    re.compile(r'^\s*(sincerely|regards|yours\s+truly|warm\s+regards|thanking\s+you)',   re.IGNORECASE),
    re.compile(r'^\s*(head\s*[–\-]\s*|hr\s+manager|director|authorized\s+signatory)',   re.IGNORECASE),
    re.compile(r'^\s*(?:mumbai|delhi|bangalore|bengaluru|pune|thane|hyderabad|chennai|kolkata|noida|gurugram),?', re.IGNORECASE),
    re.compile(r'^\s*(?:date|to|from|cc|bcc|ref)\s*:',                 re.IGNORECASE),
    re.compile(r'^\s*\d{1,2}\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)',    re.IGNORECASE),
    re.compile(r'we\s+look\s+forward',                                  re.IGNORECASE),
    re.compile(r'please\s+feel\s+free\s+to\s+contact',                 re.IGNORECASE),
    re.compile(r'^\s*(?:Mr\.|Ms\.|Mrs\.|Dr\.)\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)+\s*$'),
    re.compile(r'^\s*[A-Z][a-z]+\s+[A-Z][a-z]+\s*$'),
    re.compile(r'pvt\.\s*ltd|private\s+limited|\bllp\b',               re.IGNORECASE),
    re.compile(r',?\s*india\s*$',                                       re.IGNORECASE),
    re.compile(r'^\s*subject\s*:',                                      re.IGNORECASE),
]

MULTI_CLAUSE_KEYWORDS = [
    "probation", "working hours", "paid leave", "provident fund",
    "health insurance", "confidential", "terminate", "notice period",
    "non-compete", "intellectual property", "gratuity", "esic"
]

def _should_skip(text: str) -> bool:
    stripped = text.strip()
    if len(stripped.split()) < 5:
        return True
    for pat in SKIP_PATTERNS:
        if pat.search(stripped):
            return True
    return False

def has_heading(text: str) -> tuple:
    for pattern in HEADING_PATTERNS:
        match = pattern.search(text.strip())
        if match:
            return True, match.group(1).strip().strip("*:").strip()
    return False, None

def _split_compound_block(text: str) -> list:
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    if len(sentences) <= 1:
        return [text]

    grouped, current = [], ""
    for sent in sentences:
        sent  = sent.strip()
        if not sent:
            continue
        lower = sent.lower()
        is_new = any(kw in lower for kw in MULTI_CLAUSE_KEYWORDS)
        if is_new and current.strip():
            grouped.append(current.strip())
            current = sent
        else:
            current = (current + " " + sent).strip()
    if current.strip():
        grouped.append(current.strip())

    return grouped if len(grouped) > 1 else [text]

def split_into_clauses(raw_text: str) -> list:
    paragraphs = re.split(r'\n\s*\n', raw_text)

    # Fallback: Gemini may produce single-newline separated text
    if len(paragraphs) <= 2:
        paragraphs = raw_text.splitlines()

    clauses = []
    for block in paragraphs:
        block = block.strip()
        if not block or _should_skip(block):
            continue

        found_heading, heading_text = has_heading(block)
        body = block.replace(heading_text, "", 1).strip().lstrip(":").strip() \
               if found_heading and heading_text else block
        if not body:
            body = block

        lower_body  = body.lower()
        multi_count = sum(1 for kw in MULTI_CLAUSE_KEYWORDS if kw in lower_body)

        if multi_count >= 2:
            for sub in _split_compound_block(body):
                if len(sub.split()) < 5:
                    continue
                clauses.append(Clause(
                    original_heading=None, text=sub, is_inferred=True
                ))
        else:
            clauses.append(Clause(
                original_heading = heading_text if found_heading else None,
                text             = body,
                is_inferred      = not found_heading
            ))

    return clauses

def detect_from_sections(sections: list) -> list:
    clauses = []
    for sec in sections:
        heading = sec.get("section_title") or sec.get("title")
        text    = sec.get("text") or sec.get("content", "")
        if not text.strip():
            continue
        has_h = bool(heading and heading.strip() and heading.lower() != "untitled")
        clauses.append(Clause(
            original_heading = heading if has_h else None,
            text             = text.strip(),
            is_inferred      = not has_h
        ))
    return clauses
