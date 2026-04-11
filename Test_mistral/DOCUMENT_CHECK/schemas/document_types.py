# # Required clauses per document type
# # Used by missing_clause_analyzer

# REQUIRED_CLAUSES = {
#     "offer_letter": [
#         "Role and Designation",
#         "Salary and Compensation",
#         "Joining Date",
#         "Probation Period",
#         "Termination Clause",
#         "Confidentiality Clause",
#         "Working Hours",
#     ],
#     "employment_contract": [
#         "Role and Designation",
#         "Salary and Compensation",
#         "Probation Period",
#         "Termination Clause",
#         "Notice Period",
#         "Confidentiality Clause",
#         "Non-Compete Clause",
#         "IP Assignment Clause",
#         "Dispute Resolution Clause",
#         "Governing Law Clause",
#         "Leave Policy",
#         "Working Hours",
#     ],
#     "nda": [
#         "Definition of Confidential Information",
#         "Obligations of Receiving Party",
#         "Exclusions from Confidentiality",
#         "Term and Duration",
#         "Remedies Clause",
#         "Governing Law Clause",
#         "Return of Information Clause",
#     ],
#     "resignation": [
#         "Notice Period",
#         "Last Working Day",
#         "Handover Responsibilities",
#         "Settlement of Dues",
#     ],
#     "company_agreement": [
#         "Parties and Recitals",
#         "Scope of Work",
#         "Payment Terms",
#         "Term and Renewal",
#         "Termination Clause",
#         "Dispute Resolution Clause",
#         "Governing Law Clause",
#         "Indemnification Clause",
#         "Limitation of Liability",
#     ],
#     "referral_letter": [
#         "Employment Period",
#         "Designation and Role",
#         "Performance Statement",
#         "Contact Information",
#     ],
#     "dispute_litigation": [
#         "Parties Identification",
#         "Statement of Claim",
#         "Relief Sought",
#         "Jurisdiction Clause",
#         "Governing Law Clause",
#         "Evidence and Exhibits",
#     ],
#     "real_estate": [
#         "Property Description",
#         "Rent and Payment Terms",
#         "Security Deposit",
#         "Maintenance Responsibilities",
#         "Termination Clause",
#         "Notice Period",
#         "Governing Law Clause",
#     ],
#     "disciplinary_notice": [
#         "Allegation Statement",
#         "Date of Incident",
#         "Expected Response",
#         "Response Deadline",
#         "Consequences of Non-Response",
#         "Right to Representation",
#     ],
# }

# # Clauses that are HIGH RISK if missing or non-compliant
# HIGH_RISK_CLAUSES = {
#     "Termination Clause",
#     "Notice Period",
#     "Salary and Compensation",
#     "Dispute Resolution Clause",
#     "Confidentiality Clause",
#     "Governing Law Clause",
#     "Probation Period",
#     "Obligations of Receiving Party",
# }

# # Keywords that signal likely non-compliance
# NON_COMPLIANT_SIGNALS = [
#     "without notice",
#     "at will",
#     "immediately terminated",
#     "no severance",
#     "waive all rights",
#     "no compensation",
#     "forfeit",
#     "sole discretion without",
#     "non-negotiable",
#     "no recourse",
# ]


import re

# ── Required clauses per document type — CORPORATE SECTOR ONLY ────────────────
REQUIRED_CLAUSES = {

    "employment_contract": [
        "Role and Designation",
        "Salary and Compensation",
        "Probation Period",
        "Termination Clause",
        "Notice Period",
        "Confidentiality Clause",
        "Non-Compete Clause",
        "Non-Solicitation Clause",
        "IP Assignment Clause",
        "Dispute Resolution Clause",
        "Governing Law Clause",
        "Leave Policy",
        "Working Hours",
        "Code of Conduct Clause",
        "POSH Compliance Clause",
    ],

    "offer_letter": [
        "Role and Designation",
        "Salary and Compensation",
        "Joining Date",
        "Probation Period",
        "Notice Period",
        "Working Hours",
        "Leave Policy",
    ],

    "nda": [
        "Definition of Confidential Information",
        "Obligations of Receiving Party",
        "Exclusions from Confidentiality",
        "Term and Duration",
        "Remedies Clause",
        "Governing Law Clause",
        "Return of Information Clause",
        "DPDP Compliance Clause",
    ],

    "non_compete_agreement": [
        "Restricted Activities",
        "Geographic Scope",
        "Duration of Restriction",
        "Non-Solicitation Clause",
        "Governing Law Clause",
        "Consideration Clause",
    ],

    "resignation": [
        "Notice Period",
        "Last Working Day",
        "Handover Responsibilities",
        "Settlement of Dues",
        "ESOP / Stock Vesting Status",
    ],

    "consulting_agreement": [
        "Scope of Work",
        "Payment Terms",
        "Confidentiality Clause",
        "IP Assignment Clause",
        "Termination Clause",
        "Independent Contractor Clause",
        "Governing Law Clause",
        "Dispute Resolution Clause",
    ],

    "esop_agreement": [
        "Grant Details",
        "Vesting Schedule",
        "Exercise Period",
        "Clawback Clause",
        "Termination Impact on ESOP",
        "Governing Law Clause",
        "Lock-in Period",
    ],

    "appraisal_letter": [
        "Performance Assessment",
        "Revised Salary and Compensation",
        "Effective Date",
        "Role and Designation",
    ],

    "internship_agreement": [
        "Role and Designation",
        "Duration of Internship",
        "Stipend Details",
        "Confidentiality Clause",
        "IP Assignment Clause",
        "Working Hours",
    ],

    "severance_agreement": [
        "Termination Date",
        "Severance Pay",
        "Full and Final Settlement",
        "Release of Claims",
        "Non-Disparagement Clause",
        "Confidentiality Clause",
        "Non-Compete Clause",
        "Governing Law Clause",
    ],

    "posh_policy": [
        "Definition of Sexual Harassment",
        "Internal Committee Details",
        "Complaint Procedure",
        "Inquiry Process",
        "Penalties and Consequences",
        "Confidentiality Clause",
        "Third Party Harassment Coverage",
    ],

    "disciplinary_notice": [
        "Allegation Statement",
        "Date of Incident",
        "Expected Response",
        "Response Deadline",
        "Right to Representation",
        "Consequences of Non-Response",
    ],

    "relieving_letter": [
        "Last Working Day",
        "Designation at Exit",
        "Full and Final Settlement Reference",
        "No Dues Confirmation",
    ],
}

# ── High-risk clause types → get full NLI + advisory treatment ───────────────
HIGH_RISK_CLAUSES = {
    "Termination Clause",
    "Notice Period",
    "Non-Compete Clause",
    "Non-Solicitation Clause",
    "Confidentiality Clause",
    "Salary and Compensation",
    "Leave Policy",
    "IP Assignment Clause",
    "Maternity Benefit Clause",
    "Gratuity Clause",
    "Provident Fund Clause",
    "Severance Pay",
    "ESOP / Stock Vesting Status",
    "Release of Claims",
    "POSH Compliance Clause",
}

# ─────────────────────────────────────────────────────────────────────────────
# DEFINITIVE VIOLATIONS — CORPORATE SECTOR
#
# Patterns EXPLICITLY illegal for corporate employees under Indian law.
# Detected by regex — zero LLM, zero hallucination.
# Format: { clause_type: [(pattern, reason, act_citation)] }
#
# NOTE: IDA "workman" provisions (§25F retrenchment) are NOT included here
# because corporate managers/executives are typically NOT "workmen" under IDA.
# The relevant acts for corporate employees are ICA, Code on Wages, Shops Act,
# Maternity Benefit Act, EPF Act, Gratuity Act, POSH Act.
# ─────────────────────────────────────────────────────────────────────────────
DEFINITIVE_VIOLATIONS: dict = {

    "Termination Clause": [
        (
            r"terminat\w*\s+without\s+(?:any\s+)?notice",
            "Termination without notice violates the employment contract — "
            "notice or pay in lieu is mandatory under the agreed terms",
            "Indian Contract Act 1872 §73 / Shops & Establishments Act"
        ),
        (
            r"no\s+severance|waive\s+(?:all\s+)?(?:rights\s+to\s+)?(?:severance|compensation)",
            "Waiving statutory severance or compensation rights is void "
            "— employees cannot contractually waive mandatory statutory entitlements",
            "Indian Contract Act 1872 §23 / Payment of Gratuity Act 1972"
        ),
    ],

    "Non-Compete Clause": [
        (
            r"(?:permanent|lifetime|indefinite)\s+non.?compete",
            "Permanent or indefinite non-compete is void as an unreasonable restraint of trade",
            "Indian Contract Act 1872 §27"
        ),
        (
            r"non.?compete\s+.{0,60}(?:worldwide|globally|across\s+all\s+countries)",
            "Worldwide non-compete is void — geographic scope must be reasonable and defined",
            "Indian Contract Act 1872 §27"
        ),
        (
            r"shall\s+not\s+(?:work|engage|be\s+employed).{0,80}(?:forever|permanently|for\s+life)",
            "Perpetual post-employment restraint is void under Indian Contract Act",
            "Indian Contract Act 1872 §27"
        ),
    ],

    "Non-Solicitation Clause": [
        (
            r"(?:permanent|lifetime|indefinite)\s+non.?solicit",
            "Permanent non-solicitation clause is an unreasonable restraint — void",
            "Indian Contract Act 1872 §27"
        ),
    ],

    "Confidentiality Clause": [
        (
            r"confidential\w*\s+.{0,60}(?:permanent|forever|for\s+life)\b",
            "Perpetual confidentiality obligation without reasonable time limit "
            "may be void as unreasonable restraint of trade",
            "Indian Contract Act 1872 §27"
        ),
    ],

    "Maternity Benefit Clause": [
        (
            r"no\s+maternity|not\s+entitled\s+to\s+maternity|"
            r"forfeit\s+maternity|waive\s+maternity",
            "Denying or waiving maternity benefits is illegal — "
            "these rights are non-negotiable for eligible employees",
            "Maternity Benefit Act 1961 §5"
        ),
        (
            r"terminat\w*\s+.{0,60}(?:pregnant|pregnancy|maternity\s+leave)",
            "Termination on grounds of pregnancy or during maternity leave is prohibited",
            "Maternity Benefit Act 1961 §12"
        ),
    ],

    "Salary and Compensation": [
        (
            r"(?:wages?|salary)\s+(?:may\s+be\s+)?(?:withheld|forfeited)\s+without",
            "Withholding salary without lawful authority is prohibited",
            "Code on Wages 2019 §17"
        ),
        (
            r"salary\s+(?:may\s+be\s+)?paid\s+(?:quarterly|annually|yearly)\b",
            "Wages must be paid monthly — quarterly or annual salary payment "
            "violates wage payment frequency rules",
            "Code on Wages 2019 §17(1)"
        ),
    ],

    "Provident Fund Clause": [
        (
            r"opt.?out\s+of\s+(?:pf|provident\s+fund)|"
            r"not\s+(?:liable|required)\s+to\s+contribute\s+(?:to\s+)?pf",
            "Employees cannot opt out of PF — "
            "contribution is mandatory for eligible establishments",
            "Employees Provident Funds Act 1952 §6"
        ),
    ],

    "Leave Policy": [
        (
            r"no\s+(?:paid\s+)?(?:leave|vacation|time.off)|"
            r"zero\s+(?:paid\s+)?(?:leave|vacation)",
            "Denying all paid leave violates minimum leave entitlements for corporate employees",
            "Shops & Establishments Act (State-specific) / Code on Wages 2019"
        ),
    ],

    "Gratuity Clause": [
        (
            r"(?:forfeit|waive|no)\s+gratuity",
            "Forfeiture of gratuity beyond statutory grounds is illegal",
            "Payment of Gratuity Act 1972 §4(6)"
        ),
    ],

    "POSH Compliance Clause": [
        (
            r"(?:no|not\s+applicable|exempt\w*)\s+.{0,40}(?:posh|sexual\s+harassment\s+policy|icc|ic\s+committee)",
            "Exempting the organisation from POSH obligations is illegal "
            "— all workplaces with 10+ employees must comply",
            "Sexual Harassment of Women at Workplace Act 2013 §4"
        ),
    ],

    "Release of Claims": [
        (
            r"waive\s+(?:all\s+)?(?:future|statutory|legal)\s+rights",
            "Blanket waiver of future statutory rights is void under Indian law "
            "— employees cannot waive rights they are yet to accrue",
            "Indian Contract Act 1872 §23"
        ),
    ],
}

# ── Legacy flat list — kept for backward compatibility ────────────────────────
NON_COMPLIANT_SIGNALS = [
    "without notice", "immediately terminated", "no severance",
    "waive all rights", "no compensation", "forfeit",
    "opt out of pf", "no maternity", "forfeit maternity",
    "permanent non-compete", "lifetime non-compete",
    "worldwide non-compete", "perpetual confidentiality",
]

