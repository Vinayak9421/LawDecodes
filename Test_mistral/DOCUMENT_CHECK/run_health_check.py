"""
Usage:
  python run_health_check.py --file path/to/document.txt --type offer_letter
  python run_health_check.py --text "Employee may be terminated without notice..." --type employment_contract

Supported types:
  offer_letter | employment_contract | nda | resignation |
  company_agreement | referral_letter | dispute_litigation |
  real_estate | disciplinary_notice
"""

import argparse, sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from DOCUMENT_CHECK.orchestrator.pipeline import run_health_check

def main():
    parser = argparse.ArgumentParser(description="LawDecodes Document Health Check")
    parser.add_argument("--file",  type=str, help="Path to document text file")
    parser.add_argument("--text",  type=str, help="Raw document text string")
    parser.add_argument("--type",  type=str, default="employment_contract",
                        help="Document type (e.g. offer_letter, nda)")
    parser.add_argument("--out",   type=str, default=None,
                        help="Optional: save annotated output to file")
    args = parser.parse_args()

    # Get input
    if args.file:
        with open(args.file, "r", encoding="utf-8", errors="replace") as f:
            raw_text = f.read()
    elif args.text:
        raw_text = args.text
    else:
        print("❌ Provide --file or --text")
        sys.exit(1)

    # Run pipeline
    result = run_health_check(
        text = raw_text,
        doc_type   = args.type,
        input_mode = "raw"
    )

    # ── Print annotated document ───────────────────────────
    print("\n" + "═"*60)
    print("         ANNOTATED DOCUMENT")
    print("═"*60)
    print(result.annotated_text)

    # ── Print terminal report ──────────────────────────────
    print(result.terminal_report)

    # ── Save if requested ─────────────────────────────────
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(result.annotated_text + "\n\n" + result.terminal_report)
        print(f"💾 Saved to {args.out}")

if __name__ == "__main__":
    main()
