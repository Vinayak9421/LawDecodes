

from enum import Enum
from dataclasses import dataclass, field
from typing import Optional

class ClauseStatus(Enum):
    VALID         = "valid"
    ADVISORY      = "advisory"
    INFERRED      = "inferred"
    NON_COMPLIANT = "non_compliant"  # ❌ Explicitly contradicts Indian act

@dataclass
class Clause:
    original_heading : Optional[str] = None
    text             : str           = ""
    is_inferred      : bool          = True
    clause_type      : Optional[str] = None
    status           : ClauseStatus  = ClauseStatus.INFERRED
    reason           : str           = ""
    advice           : str           = ""
    relevant_act     : str           = ""
    law_says         : str           = ""   # what the act actually says

@dataclass
class HealthCheckResult:
    doc_type        : str  = ""
    clauses         : list = field(default_factory=list)
    missing_clauses : list = field(default_factory=list)
    annotated_text  : str  = ""
    terminal_report : str  = ""
