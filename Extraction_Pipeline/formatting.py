import os
import subprocess
from docx import Document
import google.generativeai as genai


# --- Configuration ---
EXTRACTED_FILE = "extracted_text.txt"

# --- IMPORTANT: Set Your API Key ---
# Set your API key as an environment variable before running.
# In your terminal (Windows): set GOOGLE_API_KEY="YOUR_API_KEY"
# In your terminal (macOS/Linux): export GOOGLE_API_KEY="YOUR_API_KEY"
try:
    genai.configure(api_key="AIzaSyAUBfHtGosXbQb9x23BOdfTxYggxjDGIs0")
except KeyError:
    print("❌ ERROR: GOOGLE_API_KEY environment variable not set.")
    print("Please set your API key before running.")
    exit()

def format_text_with_gemini(file_path):
    """
    Reads text, formats it with Gemini, and writes it back to the same file.
    """
    print(f"🤖 2. Formatting text in {file_path} with Gemini API...")
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            raw_text = f.read()

        if not raw_text.strip():
            print("⚠️ Warning: Extracted text is empty. Skipping formatting.")
            return True

        model = genai.GenerativeModel(model_name="gemini-2.5-flash")
        
        prompt = f"""
Reformat the following extracted document text. Your task is to ensure it is clean and well-structured.
Rules:
1. Preserve all original content.
2. Place a blank line (two newlines) before and after every section header.
3. Ensure paragraphs are separated by a single newline.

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
    


if __name__ == "__main__":
    format_text_with_gemini(EXTRACTED_FILE)