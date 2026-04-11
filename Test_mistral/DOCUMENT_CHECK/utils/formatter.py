# from DOCUMENT_CHECK.schemas.clause_schema import Clause, ClauseStatus, HealthCheckResult

# STATUS_ICON = {
#     ClauseStatus.VALID        : "✔",
#     ClauseStatus.NON_COMPLIANT: "✘",
#     ClauseStatus.INFERRED     : "⚠",
# }

# def build_annotated_document(clauses: list) -> str:
#     lines = []
#     for clause in clauses:
#         icon        = STATUS_ICON[clause.status]
#         clause_type = clause.clause_type or "Unknown Clause"

#         if clause.status == ClauseStatus.INFERRED:
#             lines.append(f"\n[Inferred Clause: {clause_type} ⚠]")
#         else:
#             lines.append(f"\n[Clause: {clause_type}]")

#         lines.append(f"{clause.text} {icon}")

#         if clause.status == ClauseStatus.NON_COMPLIANT and clause.reason:
#             lines.append(f"  ↳ Reason: {clause.reason}")

#     return "\n".join(lines)

# def build_terminal_report(result: HealthCheckResult) -> str:
#     non_compliant = [c for c in result.clauses if c.status == ClauseStatus.NON_COMPLIANT]
#     inferred      = [c for c in result.clauses if c.status == ClauseStatus.INFERRED]
#     valid         = [c for c in result.clauses if c.status == ClauseStatus.VALID]

#     lines = []
#     lines.append("\n" + "═" * 60)
#     lines.append("         DOCUMENT HEALTH REPORT")
#     lines.append(f"         Document Type : {result.doc_type.replace('_', ' ').upper()}")
#     lines.append("═" * 60)

#     # ── Non-compliant ──────────────────────────────────────────────────────────
#     if non_compliant:
#         lines.append(f"\n❌  Non-Compliant Clauses ({len(non_compliant)}):")
#         for i, c in enumerate(non_compliant, 1):
#             lines.append(f"  {i}. {c.clause_type or 'Unknown'}")
#             if c.relevant_act:
#                 lines.append(f"     Act    : {c.relevant_act}")
#             if c.reason:
#                 lines.append(f"     Reason : {c.reason}")
#     else:
#         lines.append("\n❌  Non-Compliant Clauses: None")

#     # ── Inferred ───────────────────────────────────────────────────────────────
#     if inferred:
#         lines.append(f"\n⚠   Inferred Clauses ({len(inferred)}):")
#         for i, c in enumerate(inferred, 1):
#             lines.append(f"  {i}. {c.clause_type or 'Unknown'}")
#             lines.append(f"     Note: No explicit heading — clause type inferred from content")
#     else:
#         lines.append("\n⚠   Inferred Clauses: None")

#     # ── Missing ────────────────────────────────────────────────────────────────
#     if result.missing_clauses:
#         lines.append(f"\n❗  Missing Clauses ({len(result.missing_clauses)}):")
#         for i, m in enumerate(result.missing_clauses, 1):
#             lines.append(f"  {i}. {m['clause']}")
#             if m.get("act"):
#                 lines.append(f"     Act    : {m['act']}")
#             if m.get("reason"):
#                 clean_reason = m["reason"].split(" [")[0].strip()
#                 lines.append(f"     Reason : {clean_reason}")
#             if m.get("risk"):
#                 lines.append(f"     Risk   : {m['risk']}")
#     else:
#         lines.append("\n❗  Missing Clauses: None")

#     # ── Valid ──────────────────────────────────────────────────────────────────
#     if valid:
#         lines.append(f"\n✔   Valid Clauses ({len(valid)}):")
#         for i, c in enumerate(valid, 1):
#             act_note = f" [{c.relevant_act}]" if c.relevant_act else ""
#             lines.append(f"  {i}. {c.clause_type or 'Unknown'}{act_note}")
#     else:
#         lines.append("\n✔   Valid Clauses: None")

#     # ── Health Score ───────────────────────────────────────────────────────────
#     total = len(result.clauses)
#     if total > 0:
#         # Inferred clauses count as partial (0.5) — they exist but lack headings
#         effective_score = (len(valid) + len(inferred) * 0.5) / total
#         score           = int(effective_score * 100)
#     else:
#         score = 0

#     filled = score // 10
#     bar    = "█" * filled + "░" * (10 - filled)

#     lines.append(f"\n{'─' * 60}")
#     lines.append(f"  Health Score : [{bar}] {score}%")
#     lines.append(f"  Total Clauses: {total}  |  "
#                  f"✔ {len(valid)}  "
#                  f"✘ {len(non_compliant)}  "
#                  f"⚠ {len(inferred)}  "
#                  f"❗ {len(result.missing_clauses)} missing")
#     lines.append("═" * 60 + "\n")

#     return "\n".join(lines)


from DOCUMENT_CHECK.schemas.clause_schema import Clause, ClauseStatus, HealthCheckResult

STATUS_ICON = {
    ClauseStatus.VALID        : "✔",
    ClauseStatus.NON_COMPLIANT: "✘",
    ClauseStatus.INFERRED     : "⚠",
    ClauseStatus.ADVISORY     : "ℹ",
}

def build_annotated_document(clauses: list) -> str:
    lines = []
    for clause in clauses:
        icon        = STATUS_ICON.get(clause.status, "⚠")
        clause_type = clause.clause_type or "Unknown Clause"

        if clause.is_inferred:
            lines.append(f"\n[Inferred Clause: {clause_type} ⚠]")
        else:
            lines.append(f"\n[Clause: {clause_type}]")

        lines.append(f"{clause.text} {icon}")

        if clause.status == ClauseStatus.NON_COMPLIANT and clause.reason:
            lines.append(f"  ↳ Violation  : {clause.reason}")
        if clause.relevant_act:
            lines.append(f"  ↳ Act        : {clause.relevant_act}")
        if clause.advice:
            lines.append(f"  ↳ Legal Note : {clause.advice}")
        if clause.law_says:
            lines.append(f"  ↳ Law Says   : {clause.law_says}")

    return "\n".join(lines)

def build_terminal_report(result: HealthCheckResult) -> str:
    non_compliant = [c for c in result.clauses if c.status == ClauseStatus.NON_COMPLIANT]
    advisory      = [c for c in result.clauses if c.status == ClauseStatus.ADVISORY]
    inferred      = [c for c in result.clauses if c.status == ClauseStatus.INFERRED]
    valid         = [c for c in result.clauses if c.status == ClauseStatus.VALID]

    lines = []
    lines.append("\n" + "═" * 60)
    lines.append("         DOCUMENT HEALTH REPORT")
    lines.append(f"         Document Type : {result.doc_type.replace('_', ' ').upper()}")
    lines.append("═" * 60)

    # ── Non-Compliant ──────────────────────────────────────────────────────────
    if non_compliant:
        lines.append(f"\n❌  Violations Found ({len(non_compliant)}):")
        for i, c in enumerate(non_compliant, 1):
            lines.append(f"  {i}. {c.clause_type or 'Unknown'}")
            if c.relevant_act:
                lines.append(f"     Act      : {c.relevant_act}")
            if c.reason:
                lines.append(f"     Violation: {c.reason}")
            if c.advice:
                lines.append(f"     Advice   : {c.advice}")
    else:
        lines.append("\n❌  Violations Found: None")

    # ── Advisory ───────────────────────────────────────────────────────────────
    if advisory:
        lines.append(f"\nℹ   Advisory Clauses ({len(advisory)}):")
        for i, c in enumerate(advisory, 1):
            lines.append(f"  {i}. {c.clause_type or 'Unknown'}")
            if c.relevant_act:
                lines.append(f"     Act       : {c.relevant_act}")
            if c.advice:
                lines.append(f"     Suggestion: {c.advice}")
            if c.law_says:
                lines.append(f"     Law Says  : {c.law_says}")
    else:
        lines.append("\nℹ   Advisory Clauses: None")

    # ── Inferred ───────────────────────────────────────────────────────────────
    if inferred:
        lines.append(f"\n⚠   Inferred Clauses ({len(inferred)}):")
        for i, c in enumerate(inferred, 1):
            lines.append(f"  {i}. {c.clause_type or 'Unknown'}")
            lines.append(f"     Note: No explicit heading — type inferred from content")
            if c.advice:
                lines.append(f"     Tip : {c.advice}")
    else:
        lines.append("\n⚠   Inferred Clauses: None")

    # ── Valid ──────────────────────────────────────────────────────────────────
    if valid:
        lines.append(f"\n✔   Valid Clauses ({len(valid)}):")
        for i, c in enumerate(valid, 1):
            act_note = f" [{c.relevant_act}]" if c.relevant_act else ""
            lines.append(f"  {i}. {c.clause_type or 'Unknown'}{act_note}")
            if c.advice:
                lines.append(f"     Note: {c.advice}")
    else:
        lines.append("\n✔   Valid Clauses: None")

    # ── Missing ────────────────────────────────────────────────────────────────
    if result.missing_clauses:
        lines.append(f"\n❗  Missing Clauses ({len(result.missing_clauses)}):")
        for i, m in enumerate(result.missing_clauses, 1):
            lines.append(f"  {i}. {m['clause']}")
            if m.get("act"):
                lines.append(f"     Act    : {m['act']}")
            if m.get("reason"):
                clean = m["reason"].split(" [")[0].strip()
                lines.append(f"     Reason : {clean}")
            if m.get("risk"):
                lines.append(f"     Risk   : {m['risk']}")
    else:
        lines.append("\n❗  Missing Clauses: None")

    # ── Health Score ───────────────────────────────────────────────────────────
    total = len(result.clauses)
    if total > 0:
        # valid=1.0, advisory=0.75, inferred=0.5, non_compliant=0.0
        score_raw = (
            len(valid)         * 1.0 +
            len(advisory)      * 0.75 +
            len(inferred)      * 0.5  +
            len(non_compliant) * 0.0
        ) / total
        score = int(score_raw * 100)
    else:
        score = 0

    filled = score // 10
    bar    = "█" * filled + "░" * (10 - filled)

    lines.append(f"\n{'─' * 60}")
    lines.append(f"  Health Score : [{bar}] {score}%")
    lines.append(
        f"  Total Clauses: {total}  |  "
        f"✔ {len(valid)}  "
        f"ℹ {len(advisory)}  "
        f"⚠ {len(inferred)}  "
        f"✘ {len(non_compliant)}  "
        f"❗ {len(result.missing_clauses)} missing"
    )
    lines.append("═" * 60 + "\n")

    return "\n".join(lines)
