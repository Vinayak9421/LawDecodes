import os
from docx import Document
import google.generativeai as genai

def extract_text_from_docx(docx_path, output_path):
    """Extracts raw text from a DOCX file."""
    print(f"📄 1. Extracting raw text from {docx_path}...")
    try:
        doc = Document(docx_path)
        with open(output_path, "w", encoding="utf-8") as f:
            for para in doc.paragraphs:
                if para.text.strip():
                    f.write(para.text + "\n")
        print(f"✅ Raw text saved to {output_path}")
        return True
    except Exception as e:
        print(f"❌ Error during text extraction: {e}")
        return False

def format_text_with_gemini(file_path):
    """
    Reads text from a file, formats it using the Gemini API,
    and writes the formatted text back to the same file.
    """
    print(f"🤖 2. Formatting text in {file_path} with Gemini API...")
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            raw_text = f.read()
        
        if not raw_text.strip():
            print("⚠️ File is empty, skipping formatting.")
            return False

        model = genai.GenerativeModel(model_name="gemini-2.5-flash")
        
        prompt = f"""
Reformat the following extracted legal document text. Your task is to ensure it is clean and well-structured.
Rules:
1. Preserve all original content.
2. Place a blank line (two newlines) before and after every section header (e.g., "1. Parties and Purpose", "Definition of Confidential Information").
3. Ensure paragraphs are separated by a single newline and subpoints should be continued on the same line.

--- BEGIN TEXT ---
{raw_text}
--- END TEXT ---
"""
        response = model.generate_content(prompt)
        formatted_text = response.text.strip()

        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(formatted_text)
            
        print(f"✅ Text in {file_path} has been formatted.")
        return True
    except Exception as e:
        print(f"❌ Gemini API call failed: {e}")
        return False