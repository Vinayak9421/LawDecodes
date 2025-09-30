import os
import google.generativeai as genai
from run_extraction import extract_text_from_docx, format_text_with_gemini
from section_wise_summarizer import SectionWiseSummarizer

# It's recommended to load API keys from environment variables for security
API_KEY = os.environ.get("GEMINI_API_KEY", "AIzaSyAUBfHtGosXbQb9x23BOdfTxYggxjDGIs0")

def main(docx_file_path: str, output_report_path: str) -> str:
    """
    Runs the complete document processing pipeline.
    It saves the intermediate and final files to the directory specified in `output_report_path`.
    """
    print("🚀 Starting the Legal Document Processing Pipeline...")

    if not API_KEY:
        print("❌ ERROR: API_KEY is not set.")
        return None
    try:
        genai.configure(api_key=API_KEY)
        print("✅ Gemini API configured successfully.")
    except Exception as e:
        print(f"❌ ERROR: API Key configuration failed. It might be invalid. {e}")
        return None

    # --- UPDATED: All output paths are derived from the provided output_report_path ---
    # This makes the function more modular and respects the backend's instructions.
    output_dir = os.path.dirname(output_report_path)
    base_name = os.path.splitext(os.path.basename(docx_file_path))[0]
    
    # The intermediate extracted file will now also be saved in the `summarized_form` folder.
    extracted_file_path = os.path.join(output_dir, f"{base_name}_extracted.txt")

    if not os.path.exists(docx_file_path):
        print(f"❌ Input file '{docx_file_path}' not found.")
        return None

    # --- Execute Pipeline Steps ---
    if not extract_text_from_docx(docx_file_path, extracted_file_path):
        print("❌ Halting process due to extraction error.")
        return None

    if not format_text_with_gemini(extracted_file_path):
        print("❌ Halting process due to formatting error.")
        if os.path.exists(extracted_file_path):
            os.remove(extracted_file_path)
        return None

    summarizer = SectionWiseSummarizer()
    summarizer.process_and_save_report(extracted_file_path, output_report_path)

    print(f"\n🎉 Full pipeline completed successfully! Report saved to {output_report_path}")
    
    # Clean up the intermediate file
    if os.path.exists(extracted_file_path):
        os.remove(extracted_file_path)
    
    return output_report_path

# This block is for direct testing of the script
if __name__ == "__main__":
    # Example of how to use it for local testing
    DOCX_FILE = "CeaseandDesistLetter.docx" 
    
    # Create the output directory if it doesn't exist for the test
    output_dir_for_test = os.path.join(os.getcwd(), "summarized_form")
    os.makedirs(output_dir_for_test, exist_ok=True)
    
    REPORT_PATH = os.path.join(output_dir_for_test, f"{os.path.splitext(DOCX_FILE)[0]}_ANALYSIS_REPORT.txt")
    
    report = main(DOCX_FILE, REPORT_PATH)
    if report:
        print(f"Test report generated at: {report}")