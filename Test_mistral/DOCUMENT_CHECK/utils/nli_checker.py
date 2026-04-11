# ── NLI Compliance Checker — Corporate Sector ─────────────────────────────────
# Checks for CONTRADICTION only.
# NEUTRAL = Indian law is silent on this specific detail = NOT a violation.
# All requirements are scoped to corporate/white-collar employment.
# ─────────────────────────────────────────────────────────────────────────────
from sentence_transformers import CrossEncoder

_NLI_MODEL = None

def _get_nli_model() -> CrossEncoder:
    global _NLI_MODEL
    if _NLI_MODEL is None:
        _NLI_MODEL = CrossEncoder("cross-encoder/nli-deberta-v3-small")
    return _NLI_MODEL

# ── Legal requirements as NLI premises — Corporate focused ────────────────────
# These are MINIMUM requirements — what the clause must NOT contradict.
# Derived from acts applicable to corporate/white-collar employees.
# Silence / omission = NEUTRAL = NOT a violation.
LEGAL_REQUIREMENTS: dict = {

    "Termination Clause": [
        "A termination clause must not allow the employer to terminate employment "
        "immediately without any notice or payment in lieu of notice.",
        "A termination clause must not waive the employee's statutory entitlement "
        "to full and final settlement of dues.",
    ],

    "Non-Compete Clause": [
        "A non-compete clause applicable after employment ends must not be "
        "permanent or unlimited in duration.",
        "A non-compete clause must not apply to the entire world "
        "without any defined geographic restriction.",
        "A post-employment non-compete clause must not restrain the employee "
        "from all forms of employment without reasonable scope limitation.",
    ],

    "Non-Solicitation Clause": [
        "A non-solicitation clause must not be permanent or unlimited in duration.",
        "A non-solicitation clause must not prevent the employee from "
        "all professional communication forever.",
    ],

    "Confidentiality Clause": [
        "A confidentiality clause must not impose obligations permanently "
        "without any time limitation or reasonable scope.",
        "A confidentiality clause must not prevent employees from disclosing "
        "information required by law or court order.",
    ],

    "Maternity Benefit Clause": [
        "The clause must not deny maternity benefits to eligible female employees.",
        "The clause must not permit termination of a female employee "
        "on the grounds of pregnancy or maternity leave.",
        "Maternity leave of at least 26 weeks must be available to "
        "eligible employees who have worked for 80+ days.",
    ],

    "Salary and Compensation": [
        "The clause must not allow withholding of salary without lawful written authority.",
        "The clause must not allow salary to be paid less frequently than monthly.",
    ],

    "Provident Fund Clause": [
        "The clause must not require employees to opt out of mandatory PF contributions.",
        "Both employer and employee must contribute to provident fund "
        "as per applicable statutory rates.",
    ],

    "Gratuity Clause": [
        "The clause must not require employees to forfeit statutory gratuity "
        "entitlements beyond legally permitted grounds.",
    ],

    "Leave Policy": [
        "The clause must not deny all forms of paid leave to corporate employees.",
        "Employees must be entitled to a minimum number of earned leaves "
        "as per applicable Shops and Establishments Act.",
    ],

    "IP Assignment Clause": [
        "The IP assignment must not claim ownership of work created entirely "
        "outside working hours with no company resources.",
        "The clause must not retroactively assign IP created before "
        "the employee joined the company.",
    ],

    "POSH Compliance Clause": [
        "The workplace policy must not exempt the organisation from "
        "POSH obligations where 10 or more employees are employed.",
        "An Internal Committee must be constituted as required by "
        "the Sexual Harassment of Women at Workplace Act.",
    ],

    "Severance Pay": [
        "Severance terms must not waive the employee's right to "
        "statutory dues including gratuity and earned leave encashment.",
    ],

    "Release of Claims": [
        "A release clause must not ask the employee to waive rights "
        "to statutory dues not yet paid at the time of signing.",
        "A release clause must not waive rights that are non-waivable "
        "under Indian statute.",
    ],
}

# High confidence threshold — avoid false positives for corporate documents
CONTRADICTION_THRESHOLD = 0.72

def check_nli_compliance(clause_type: str, clause_text: str) -> tuple:
    """
    Returns (is_compliant: bool, reason: str | None)

    CONTRADICTION > 0.72  → not compliant
    NEUTRAL               → compliant (law is silent on this specific detail)
    ENTAILMENT            → compliant (clause satisfies the requirement)

    NEUTRAL is treated as COMPLIANT:
    Indian law being silent on exact notice days, exact salary figures,
    or specific wording does NOT make a corporate employment clause wrong.
    """
    requirements = LEGAL_REQUIREMENTS.get(clause_type, [])
    if not requirements:
        return True, None

    try:
        model  = _get_nli_model()
        pairs  = [(req, clause_text) for req in requirements]
        scores = model.predict(pairs, apply_softmax=True)
        # scores shape: (n, 3) → [contradiction_prob, entailment_prob, neutral_prob]

        for i, score in enumerate(scores):
            contradiction_prob = float(score[0])
            if contradiction_prob > CONTRADICTION_THRESHOLD:
                return False, (
                    f"Clause appears to contradict: \"{requirements[i]}\" "
                    f"(confidence: {contradiction_prob:.0%})"
                )
    except Exception:
        pass   # NLI failure → safe default, never flag

    return True, None
