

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

