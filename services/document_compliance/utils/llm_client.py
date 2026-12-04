

# ─────────────────────────────────────────────────────────────────────────────

import re, json
from services.common.llm_router import call_llm as _router_call_llm

def call_llm(prompt: str, max_tokens: int = 800) -> str:
    """Single LLM call — Multi-tier router with key rotation."""
    return _router_call_llm(prompt, max_tokens=max_tokens, temperature=0.0)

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

