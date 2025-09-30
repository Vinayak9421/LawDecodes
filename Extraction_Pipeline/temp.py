import re
import os
import sys
import google.generativeai as genai
from docx import Document
from typing import List, Dict
from dataclasses import dataclass

# Add summary and Extraction_Pipeline paths to system path to import necessary modules
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from summary.models.t5_summarizer import T5LegalSummarizer
from Extraction_Pipeline.legal_ner import LegalNER

# --- IMPORTANT: Set Your API Key ---
try:
    # It is strongly recommended to use environment variables for security
    # Example: os.environ["GOOGLE_API_KEY"]
    genai.configure(api_key="AIzaSyB7Ajfvqzg7qwBt7NnqhGe1djkzZeej1-0") # <-- PASTE YOUR KEY HERE
except Exception as e:
    print(f"❌ ERROR: API Key configuration failed. {e}")
    exit()


@dataclass
class DocumentSection:
    """Represents a single, logical section of a legal document."""
    title: str
    content: str

class IntelligentSummarizer:
    """
    An integrated pipeline to extract, clean, sectionize, and summarize
    legal documents from DOCX files with high accuracy using the Gemini API.
    """
    def __init__(self):
        # Initialize the local models for NER and Summarization
        self.ner = LegalNER()
        model_path = os.path.join(os.path.dirname(__file__), '..', 'Summary', 'outputs', 'models', 'final_model')
        self.summarizer = T5LegalSummarizer(model_path)
        self.summarizer.load_trained_model(model_path)
        # Initialize the Gemini model for formatting
        self.gemini_formatter = genai.GenerativeModel(model_name="gemini-1.5-flash")
        print("✅ Intelligent Summarizer Initialized.")

    def extract_raw_text(self, docx_path: str) -> str:
        """Extracts raw, unstructured text from a DOCX file."""
        print(f"📄 1. Extracting raw text from {docx_path}...")
        doc = Document(docx_path)
        return "\n".join([para.text.strip() for para in doc.paragraphs if para.text.strip()])

    def format_with_gemini(self, raw_text: str) -> str:
        """Uses the Gemini API to intelligently reformat the text."""
        print("🤖 2. Formatting text with Gemini API for perfect structure...")
        prompt = f"""
Reformat the following extracted legal document text. Your task is to ensure it is clean and well-structured.
Rules:
1.  Preserve all original content.
2.  Identify all distinct section headers (e.g., "SECTION 1. DEFINITIONS", "1.1. Services").
3.  Place a blank line (two newlines) **before and after** every main section header (e.g., "SECTION 1. DEFINITIONS").
4.  Ensure individual paragraphs and sub-points are separated by a single newline.

--- BEGIN TEXT ---
{raw_text}
--- END TEXT ---
"""
        try:
            response = self.gemini_formatter.generate_content(prompt)
            print("✅ Gemini formatting successful.")
            return response.text.strip()
        except Exception as e:
            print(f"❌ Gemini API call failed: {e}. Returning raw text.")
            return raw_text

    def split_into_sections(self, formatted_text: str) -> List[DocumentSection]:
        """Splits the perfectly formatted text into logical sections."""
        print("🔍 3. Splitting document into sections...")
        sections = []
        # This pattern now works reliably because the text is pre-formatted.
        header_pattern = re.compile(r'^(SECTION\s+\d+\..*|WHEREAS.*|IN WITNESS WHEREOF.*)', re.IGNORECASE | re.MULTILINE)
        headers = list(header_pattern.finditer(formatted_text))

        if not headers:
            sections.append(DocumentSection("Complete Document", formatted_text))
            return sections

        intro_end = headers[0].start()
        intro_content = formatted_text[:intro_end].strip()
        if intro_content:
            sections.append(DocumentSection("Introduction", intro_content))

        for i, header_match in enumerate(headers):
            section_title = header_match.group(0).strip()
            start_pos = header_match.end()
            end_pos = headers[i + 1].start() if i + 1 < len(headers) else len(formatted_text)
            section_content = formatted_text[start_pos:end_pos].strip()
            if section_content:
                sections.append(DocumentSection(section_title, section_content))
        
        print(f"✅ Found {len(sections)} sections.")
        return sections

    def summarize_document(self, docx_path: str):
        """Main pipeline: extract -> format -> split -> summarize -> report."""
        raw_text = self.extract_raw_text(docx_path)
        formatted_text = self.format_with_gemini(raw_text)
        document_sections = self.split_into_sections(formatted_text)

        print("✍️ 4. Generating summary for each section...")
        summaries = []
        for section in document_sections:
            entity_summary = self.ner.create_entity_summary(self.ner.extract_entities(section.content))
            prompt = f"Summarize the key legal points of '{section.title}':\n\nText:\n{section.content}"
            max_length = min(400, max(60, int(len(section.content.split()) * 0.7)))
            summary = self.summarizer.generate_summary(prompt.strip(), max_length=max_length)
            summaries.append({'title': section.title, 'summary': summary})
            print(f"   - Summarized '{section.title}'")

        print("\n\n" + "="*80)
        print("COMPREHENSIVE LEGAL DOCUMENT ANALYSIS REPORT")
        print("="*80 + "\n")
        print("🎯 EXECUTIVE SUMMARY")
        print("-" * 50)
        for s in summaries:
            print(f"\n- **{s['title']}**:\n  {s['summary']}")
        print("\n" + "="*80)

if __name__ == "__main__":
    DOCX_FILE = "SOFTWARE.docx" 
    if os.path.exists(DOCX_FILE):
        pipeline = IntelligentSummarizer()
        pipeline.summarize_document(DOCX_FILE)
    else:
        print(f"❌ Error: Input file '{DOCX_FILE}' not found.")