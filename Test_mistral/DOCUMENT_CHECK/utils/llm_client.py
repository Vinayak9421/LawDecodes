# import re, json
# import ollama

# MODEL = "mistral"

# def call_llm(prompt: str, max_tokens: int = 800) -> str:
#     """Single entry point for all DOCUMENT_CHECK LLM calls — Mistral via Ollama."""
#     res = ollama.chat(
#         model   = MODEL,
#         messages= [{"role": "user", "content": prompt}],
#         options = {"temperature": 0.0, "num_predict": max_tokens}
#     )
#     return res["message"]["content"].strip()

# def extract_json_array(text: str) -> list:
#     text = re.sub(r"```(?:json)?", "", text).strip().rstrip("`").strip()
#     arr_match = re.search(r'\[.*\]', text, re.DOTALL)
#     if arr_match:
#         return json.loads(arr_match.group())
#     return json.loads(text)

# def extract_json_object(text: str) -> dict:
#     text = re.sub(r"```(?:json)?", "", text).strip().rstrip("`").strip()
#     obj_match = re.search(r'\{.*\}', text, re.DOTALL)
#     if obj_match:
#         return json.loads(obj_match.group())
#     return json.loads(text)

# ── DOCUMENT_CHECK LLM client ─────────────────────────────────────────────────
# Uses Ollama Mistral ONLY.
# Gemini is used exclusively in Extraction_Pipeline for document formatting.
# This module must never be imported by the chatbot's Graph RAG + CAG pipeline.
# ─────────────────────────────────────────────────────────────────────────────

import re, json
import ollama

MODEL = "mistral"

def call_llm(prompt: str, max_tokens: int = 800) -> str:
    """Single LLM call — Mistral via Ollama. Used only in DOCUMENT_CHECK."""
    res = ollama.chat(
        model    = MODEL,
        messages = [{"role": "user", "content": prompt}],
        options  = {"temperature": 0.0, "num_predict": max_tokens}
    )
    return res["message"]["content"].strip()

def extract_json_array(text: str) -> list:
    text = re.sub(r"```(?:json)?", "", text).strip().rstrip("`").strip()
    arr  = re.search(r'\[.*\]', text, re.DOTALL)
    if arr:
        return json.loads(arr.group())
    return json.loads(text)

def extract_json_object(text: str) -> dict:
    text = re.sub(r"```(?:json)?", "", text).strip().rstrip("`").strip()
    obj  = re.search(r'\{.*\}', text, re.DOTALL)
    if obj:
        return json.loads(obj.group())
    return json.loads(text)

