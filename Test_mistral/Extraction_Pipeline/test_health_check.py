# """
# Terminal test runner for Document Health Check.
# Usage:
#   python Extraction_Pipeline/test_health_check.py --file path/to/doc.docx --type employment_contract
#   python Extraction_Pipeline/test_health_check.py --file contract.pdf --type nda
#   python Extraction_Pipeline/test_health_check.py --file offer.txt --type offer_letter
# """

# import os
# import sys
# import argparse
# import logging

# # ── Path setup ─────────────────────────────────────────────────────────────────
# BASE_DIR    = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
# EXTRACT_DIR = os.path.dirname(os.path.abspath(__file__))
# sys.path.insert(0, BASE_DIR)
# sys.path.insert(0, EXTRACT_DIR)

# # Load .env for GOOGLE_API_KEY
# from dotenv import load_dotenv
# load_dotenv(os.path.join(BASE_DIR, ".env"))

# logging.basicConfig(level=logging.INFO, format="%(levelname)s - %(message)s")

# # ── Direct imports (NO main_flow — avoids T5/summary chain) ───────────────────
# from run_extraction import extract_text_from_docx, format_text_with_gemini
# from DOCUMENT_CHECK.orchestrator.pipeline import run_health_check

# SUPPORTED_TYPES = [
#     "offer_letter", "employment_contract", "nda", "resignation",
#     "company_agreement", "referral_letter", "dispute_litigation",
#     "real_estate", "disciplinary_notice"
# ]

# def extract_text(input_file: str, extracted_path: str) -> bool:
#     """
#     Lightweight extractor — only uses run_extraction + text_photo.
#     No T5, no summarizer, no main_flow import.
#     """
#     ext = os.path.splitext(input_file)[1].lower()

#     if ext == ".docx":
#         logging.info("Routing to DOCX extractor...")
#         return extract_text_from_docx(input_file, extracted_path)

#     elif ext == ".txt":
#         logging.info("Routing to TXT normalizer...")
#         try:
#             with open(input_file, "r", encoding="utf-8", errors="ignore") as infile, \
#                  open(extracted_path, "w", encoding="utf-8") as outfile:
#                 for line in infile:
#                     cleaned = line.strip()
#                     if cleaned:
#                         outfile.write(cleaned + "\n")
#             return True
#         except Exception as e:
#             logging.error(f"TXT normalization failed: {e}")
#             return False

#     elif ext == ".pdf":
#         logging.info("Routing to PDF extractor (EasyOCR)...")
#         try:
#             from text_photo import UniversalTextExtractor
#             extractor = UniversalTextExtractor(languages=["en"], gpu=False)
#             text = extractor.extract_text_from_pdf(input_file)
#             extractor.save_text(text, extracted_path)
#             return True
#         except Exception as e:
#             logging.error(f"PDF extraction failed: {e}")
#             return False

#     elif ext in [".png", ".jpg", ".jpeg", ".bmp", ".tiff"]:
#         logging.info("Routing to Image OCR extractor...")
#         try:
#             from text_photo import UniversalTextExtractor
#             extractor = UniversalTextExtractor(languages=["en"], gpu=False)
#             text = extractor.extract_text_from_image(input_file)
#             extractor.save_text(text, extracted_path)
#             return True
#         except Exception as e:
#             logging.error(f"Image OCR failed: {e}")
#             return False

#     else:
#         logging.error(f"Unsupported file type: {ext}")
#         return False


# def main():
#     parser = argparse.ArgumentParser(
#         description="LawDecodes — Document Health Check Terminal Runner"
#     )
#     parser.add_argument("--file",  required=True,
#                         help="Path to document (.docx/.pdf/.txt/.jpg/.png)")
#     parser.add_argument("--type",  default="employment_contract",
#                         choices=SUPPORTED_TYPES,
#                         help="Document type for compliance checking")
#     parser.add_argument("--save",  action="store_true",
#                         help="Save annotated report to .txt file")
#     parser.add_argument("--no-gemini", action="store_true",
#                         help="Skip Gemini formatting step (faster, offline mode)")
#     args = parser.parse_args()

#     # ── Validate input ─────────────────────────────────────────────────────────
#     if not os.path.exists(args.file):
#         print(f"\n❌ File not found: {args.file}")
#         sys.exit(1)

#     print(f"\n⚖️  LawDecodes — Document Health Check")
#     print(f"   File         : {os.path.basename(args.file)}")
#     print(f"   Document Type: {args.type.replace('_', ' ').title()}")
#     print("─" * 55)

#     # ── Step 1: Extract text ───────────────────────────────────────────────────
#     print("\n📄 [Step 1/3] Extracting text...")
#     base_name      = os.path.splitext(args.file)[0]
#     extracted_path = base_name + "_hc_temp.txt"

#     success = extract_text(args.file, extracted_path)

#     if not success or not os.path.exists(extracted_path):
#         print("❌ Text extraction failed.")
#         sys.exit(1)

#     with open(extracted_path, "r", encoding="utf-8", errors="replace") as f:
#         extracted_text = f.read()

#     if not extracted_text.strip():
#         print("❌ Extracted text is empty.")
#         os.remove(extracted_path)
#         sys.exit(1)

#     print(f"   ✅ Extracted {len(extracted_text.split())} words")

#     # ── Step 2: Optional Gemini formatting ────────────────────────────────────
#     if not args.no_gemini:
#         print("\n🤖 [Step 2/3] Gemini formatting (use --no-gemini to skip)...")
#         try:
#             formatted = format_text_with_gemini(extracted_path)
#             if formatted:
#                 extracted_text = formatted
#                 print("   ✅ Gemini formatting applied — clause detection improved")
#             else:
#                 print("   ⚠️  Gemini formatting returned empty — using raw text")
#         except Exception as e:
#             print(f"   ⚠️  Gemini formatting failed ({e}) — using raw text")
#     else:
#         print("\n⏭️  [Step 2/3] Gemini formatting skipped (--no-gemini flag set)")

#     # ── Step 3: Health Check ───────────────────────────────────────────────────
#     print("\n🔍 [Step 3/3] Running Health Check scan...\n")
#     result = run_health_check(
#         text = extracted_text,
#         doc_type   = args.type,
#         input_mode = "raw"
#     )

#     # ── Output ─────────────────────────────────────────────────────────────────
#     print("\n" + "═" * 60)
#     print("         ANNOTATED DOCUMENT")
#     print("═" * 60)
#     print(result.annotated_text)
#     print(result.terminal_report)

#     # ── Save ───────────────────────────────────────────────────────────────────
#     if args.save:
#         out_path = base_name + "_HEALTH_REPORT.txt"
#         with open(out_path, "w", encoding="utf-8") as f:
#             f.write("ANNOTATED DOCUMENT\n" + "=" * 60 + "\n")
#             f.write(result.annotated_text)
#             f.write("\n\n")
#             f.write(result.terminal_report)
#         print(f"\n💾 Report saved → {out_path}")

#     # ── Cleanup ────────────────────────────────────────────────────────────────
#     if os.path.exists(extracted_path):
#         os.remove(extracted_path)


# if __name__ == "__main__":
#     main()


"""
Terminal test runner for Document Health Check.
Usage:
  python Extraction_Pipeline/test_health_check.py --file path/to/doc.docx --type employment_contract
  python Extraction_Pipeline/test_health_check.py --file contract.pdf --type nda
  python Extraction_Pipeline/test_health_check.py --file offer.txt --type offer_letter
"""

import os
import sys
import argparse
import logging

# ── Path setup ─────────────────────────────────────────────────────────────────
BASE_DIR    = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
EXTRACT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)
sys.path.insert(0, EXTRACT_DIR)

from dotenv import load_dotenv
load_dotenv(os.path.join(BASE_DIR, ".env"))

logging.basicConfig(level=logging.INFO, format="%(levelname)s - %(message)s")

from run_extraction import extract_text_from_docx, format_text_with_gemini
from DOCUMENT_CHECK.orchestrator.pipeline import run_health_check

SUPPORTED_TYPES = [
    "offer_letter", "employment_contract", "nda", "resignation",
    "company_agreement", "referral_letter", "dispute_litigation",
    "real_estate", "disciplinary_notice", "consulting_agreement",
    "esop_agreement", "appraisal_letter", "internship_agreement",
    "severance_agreement", "posh_policy", "relieving_letter",
]


def extract_text(input_file: str, extracted_path: str) -> bool:
    ext = os.path.splitext(input_file)[1].lower()

    if ext == ".docx":
        logging.info("Routing to DOCX extractor...")
        return extract_text_from_docx(input_file, extracted_path)

    elif ext == ".txt":
        logging.info("Routing to TXT normalizer...")
        try:
            with open(input_file, "r", encoding="utf-8", errors="ignore") as infile, \
                 open(extracted_path, "w", encoding="utf-8") as outfile:
                for line in infile:
                    cleaned = line.strip()
                    if cleaned:
                        outfile.write(cleaned + "\n")
            return True
        except Exception as e:
            logging.error(f"TXT normalization failed: {e}")
            return False

    elif ext == ".pdf":
        logging.info("Routing to PDF extractor (EasyOCR)...")
        try:
            from text_photo import UniversalTextExtractor
            extractor = UniversalTextExtractor(languages=["en"], gpu=False)
            text = extractor.extract_text_from_pdf(input_file)
            extractor.save_text(text, extracted_path)
            return True
        except Exception as e:
            logging.error(f"PDF extraction failed: {e}")
            return False

    elif ext in [".png", ".jpg", ".jpeg", ".bmp", ".tiff"]:
        logging.info("Routing to Image OCR extractor...")
        try:
            from text_photo import UniversalTextExtractor
            extractor = UniversalTextExtractor(languages=["en"], gpu=False)
            text = extractor.extract_text_from_image(input_file)
            extractor.save_text(text, extracted_path)
            return True
        except Exception as e:
            logging.error(f"Image OCR failed: {e}")
            return False

    else:
        logging.error(f"Unsupported file type: {ext}")
        return False


def main():
    parser = argparse.ArgumentParser(
        description="LawDecodes — Document Health Check Terminal Runner"
    )
    parser.add_argument("--file",      required=True,
                        help="Path to document (.docx/.pdf/.txt/.jpg/.png)")
    parser.add_argument("--type",      default="employment_contract",
                        choices=SUPPORTED_TYPES,
                        help="Document type for compliance checking")
    parser.add_argument("--save",      action="store_true",
                        help="Save annotated report to .txt file")
    parser.add_argument("--no-gemini", action="store_true",
                        help="Skip Gemini formatting step (faster, offline mode)")
    args = parser.parse_args()

    # ── Validate input ─────────────────────────────────────────────────────────
    if not os.path.exists(args.file):
        print(f"\n❌ File not found: {args.file}")
        sys.exit(1)

    print(f"\n⚖️  LawDecodes — Document Health Check")
    print(f"   File         : {os.path.basename(args.file)}")
    print(f"   Document Type: {args.type.replace('_', ' ').title()}")
    print("─" * 55)

    # ── Step 1: Extract text ───────────────────────────────────────────────────
    print("\n📄 [Step 1/3] Extracting text...")
    base_name      = os.path.splitext(args.file)[0]
    extracted_path = base_name + "_hc_temp.txt"

    success = extract_text(args.file, extracted_path)

    if not success or not os.path.exists(extracted_path):
        print("❌ Text extraction failed.")
        sys.exit(1)

    with open(extracted_path, "r", encoding="utf-8", errors="replace") as f:
        extracted_text = f.read()

    if not extracted_text.strip():
        print("❌ Extracted text is empty.")
        os.remove(extracted_path)
        sys.exit(1)

    print(f"   ✅ Extracted {len(extracted_text.split())} words")

    # ── Step 2: Optional Gemini formatting ────────────────────────────────────
    if not args.no_gemini:
        print("\n🤖 [Step 2/3] Gemini formatting (use --no-gemini to skip)...")
        try:
            formatted = format_text_with_gemini(extracted_path)
            if formatted:
                extracted_text = formatted
                print("   ✅ Gemini formatting applied — clause detection improved")
            else:
                print("   ⚠️  Gemini formatting returned empty — using raw text")
        except Exception as e:
            print(f"   ⚠️  Gemini formatting failed ({e}) — using raw text")
    else:
        print("\n⏭️  [Step 2/3] Gemini formatting skipped (--no-gemini flag set)")

    # ── Step 3: Health Check ───────────────────────────────────────────────────
    # run_health_check() internally prints the full annotated report + health
    # report to terminal. The returned dict is used only for --save.
    print("\n🔍 [Step 3/3] Running Health Check scan...\n")

    result = run_health_check(
        text       = extracted_text,
        doc_type   = args.type,
        use_gemini = False,    # Gemini already applied above — don't double-run
        verbose    = True,
    )

    # ── Save ───────────────────────────────────────────────────────────────────
    if args.save:
        out_path = base_name + "_HEALTH_REPORT.txt"
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(result["report_text"])
        print(f"\n💾 Report saved → {out_path}")

    # ── Summary line ──────────────────────────────────────────────────────────
    print(f"\n✅ Health Check complete — Score: {result['score']}%")
    print(f"   Detected : {len(result['clauses'])} clauses")
    print(f"   Missing  : {len(result['missing'])} clauses")

    # ── Cleanup ────────────────────────────────────────────────────────────────
    if os.path.exists(extracted_path):
        os.remove(extracted_path)


if __name__ == "__main__":
    main()
