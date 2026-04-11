# from dataclasses import dataclass, field
# from enum import Enum
# from typing import Optional

# class ClauseStatus(Enum):
#     VALID          = "valid"
#     NON_COMPLIANT  = "non_compliant"
#     INFERRED       = "inferred"

# class DocType(Enum):
#     OFFER_LETTER          = "offer_letter"
#     EMPLOYMENT_CONTRACT   = "employment_contract"
#     NDA                   = "nda"
#     RESIGNATION           = "resignation"
#     COMPANY_AGREEMENT     = "company_agreement"
#     REFERRAL_LETTER       = "referral_letter"
#     DISPUTE_LITIGATION    = "dispute_litigation"
#     REAL_ESTATE           = "real_estate"
#     DISCIPLINARY_NOTICE   = "disciplinary_notice"

# @dataclass
# class Clause:
#     original_heading : Optional[str]     # None if no heading in doc
#     text             : str
#     clause_type      : Optional[str] = None     # normalized type
#     status           : ClauseStatus    = ClauseStatus.VALID
#     reason           : Optional[str]   = None
#     is_inferred      : bool            = False
#     relevant_act     : Optional[str]   = None
#     section_number   : Optional[str]   = None

# @dataclass
# class HealthCheckResult:
#     doc_type          : str
#     clauses           : list = field(default_factory=list)   # list[Clause]
#     missing_clauses   : list = field(default_factory=list)   # list[str]
#     annotated_text    : str  = ""
#     terminal_report   : str  = ""


from enum import Enum
from dataclasses import dataclass, field
from typing import Optional

class ClauseStatus(Enum):
    VALID         = "valid"          # ✔ Meets legal requirements
    ADVISORY      = "advisory"       # ℹ Legal but can be strengthened
    INFERRED      = "inferred"       # ⚠ No heading — type inferred from content
    NON_COMPLIANT = "non_compliant"  # ❌ Explicitly contradicts Indian act

@dataclass
class Clause:
    original_heading : Optional[str] = None
    text             : str           = ""
    is_inferred      : bool          = True
    clause_type      : Optional[str] = None
    status           : ClauseStatus  = ClauseStatus.INFERRED
    reason           : str           = ""   # violation reason (NON_COMPLIANT only)
    advice           : str           = ""   # advisory message for user
    relevant_act     : str           = ""   # act name + section
    law_says         : str           = ""   # what the act actually says

@dataclass
class HealthCheckResult:
    doc_type        : str  = ""
    clauses         : list = field(default_factory=list)
    missing_clauses : list = field(default_factory=list)
    annotated_text  : str  = ""
    terminal_report : str  = ""
