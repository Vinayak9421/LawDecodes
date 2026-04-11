# # Maps varied LLM outputs to canonical clause names

# NORMALIZATION_MAP = {
#     "termination"         : "Termination Clause",
#     "salary"              : "Salary and Compensation",
#     "compensation"        : "Salary and Compensation",
#     "remuneration"        : "Salary and Compensation",
#     "notice"              : "Notice Period",
#     "confidential"        : "Confidentiality Clause",
#     "non-disclosure"      : "Confidentiality Clause",
#     "nda"                 : "Confidentiality Clause",
#     "probation"           : "Probation Period",
#     "dispute"             : "Dispute Resolution Clause",
#     "arbitration"         : "Dispute Resolution Clause",
#     "governing law"       : "Governing Law Clause",
#     "jurisdiction"        : "Governing Law Clause",
#     "non-compete"         : "Non-Compete Clause",
#     "intellectual property": "IP Assignment Clause",
#     "ip assignment"       : "IP Assignment Clause",
#     "leave"               : "Leave Policy",
#     "working hours"       : "Working Hours",
#     "joining"             : "Joining Date",
#     "role"                : "Role and Designation",
#     "designation"         : "Role and Designation",
#     "gratuity"            : "Gratuity Clause",
#     "retrenchment"        : "Retrenchment Clause",
#     "maternity"           : "Maternity Benefit Clause",
#     "pf"                  : "Provident Fund Clause",
#     "provident fund"      : "Provident Fund Clause",
#     "indemnif"            : "Indemnification Clause",
#     "liability"           : "Limitation of Liability",
#     "allegation"          : "Allegation Statement",
#     "handover"            : "Handover Responsibilities",
#     "property"            : "Property Description",
#     "rent"                : "Rent and Payment Terms",
#     "deposit"             : "Security Deposit",
#     "ctc"                 : "Salary and Compensation",
#     "cost to company"     : "Salary and Compensation",
#     "job offer"           : "Role and Designation",
#     "offer"               : "Role and Designation",
#     "subject"             : "Role and Designation",
#     "employment offer"    : "Role and Designation",
#     "benefits"            : "Provident Fund Clause",
#     "statutory"           : "Provident Fund Clause",
# }

# def normalize_clause_name(raw: str) -> str:
#     if not raw:
#         return "General Clause"
#     lower = raw.lower()
#     for keyword, normalized in NORMALIZATION_MAP.items():
#         if keyword in lower:
#             return normalized
#     # Title-case the LLM output as fallback
#     return raw.strip().title()



NORMALIZATION_MAP = {
    # Salary
    "salary"             : "Salary and Compensation",
    "compensation"       : "Salary and Compensation",
    "remuneration"       : "Salary and Compensation",
    "ctc"                : "Salary and Compensation",
    "cost to company"    : "Salary and Compensation",
    "wages"              : "Salary and Compensation",
    "pay "               : "Salary and Compensation",
    # Role
    "role"               : "Role and Designation",
    "designation"        : "Role and Designation",
    "job offer"          : "Role and Designation",
    "offer letter"       : "Role and Designation",
    "employment offer"   : "Role and Designation",
    "position"           : "Role and Designation",
    "subject"            : "Role and Designation",
    # Termination / Notice
    "termination"        : "Termination Clause",
    "terminate"          : "Termination Clause",
    "notice period"      : "Notice Period",
    "notice"             : "Notice Period",
    "resignation"        : "Notice Period",
    # Probation
    "probation"          : "Probation Period",
    # Confidentiality
    "confidential"       : "Confidentiality Clause",
    "non-disclosure"     : "Confidentiality Clause",
    "nda"                : "Confidentiality Clause",
    "disclosure"         : "Confidentiality Clause",
    # Non-compete / IP
    "non-compete"        : "Non-Compete Clause",
    "compete"            : "Non-Compete Clause",
    "intellectual property": "IP Assignment Clause",
    "ip assignment"      : "IP Assignment Clause",
    "ip rights"          : "IP Assignment Clause",
    "inventions"         : "IP Assignment Clause",
    # Leave / Hours
    "leave"              : "Leave Policy",
    "working hours"      : "Working Hours",
    "office hours"       : "Working Hours",
    "work hours"         : "Working Hours",
    # Benefits
    "benefits"           : "Provident Fund Clause",
    "provident fund"     : "Provident Fund Clause",
    "pf "                : "Provident Fund Clause",
    "esic"               : "Provident Fund Clause",
    "esi "               : "Provident Fund Clause",
    "statutory"          : "Provident Fund Clause",
    "gratuity"           : "Gratuity Clause",
    "maternity"          : "Maternity Benefit Clause",
    # Dispute / Law
    "dispute"            : "Dispute Resolution Clause",
    "arbitration"        : "Dispute Resolution Clause",
    "mediation"          : "Dispute Resolution Clause",
    "governing law"      : "Governing Law Clause",
    "jurisdiction"       : "Governing Law Clause",
    # Joining
    "joining"            : "Joining Date",
    "commencement"       : "Joining Date",
    # Indemnity
    "indemnif"           : "Indemnification Clause",
    "liability"          : "Limitation of Liability",
    # Disciplinary
    "allegation"         : "Allegation Statement",
    "misconduct"         : "Allegation Statement",
    "disciplinary"       : "Allegation Statement",
    "show cause"         : "Allegation Statement",
    "handover"           : "Handover Responsibilities",
    # Real estate
    "property"           : "Property Description",
    "rent"               : "Rent and Payment Terms",
    "deposit"            : "Security Deposit",
    "maintenance"        : "Maintenance Responsibilities",
    # NDA-specific
    "exclusion"          : "Exclusions from Confidentiality",
    "return of"          : "Return of Information Clause",
    "remedies"           : "Remedies Clause",
    "term and duration"  : "Term and Duration",
    "duration"           : "Term and Duration",
}

def normalize_clause_name(raw: str) -> str:
    if not raw:
        return "General Clause"
    lower = raw.lower().strip()

    best_match, best_len = None, 0
    for keyword, normalized in NORMALIZATION_MAP.items():
        if keyword in lower and len(keyword) > best_len:
            best_match = normalized
            best_len   = len(keyword)

    if best_match:
        return best_match

    cleaned = raw.strip().title()
    if not cleaned.lower().endswith("clause") and len(cleaned.split()) <= 3:
        cleaned = cleaned + " Clause"
    return cleaned
