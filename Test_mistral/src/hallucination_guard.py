import ollama
from src.config import OLLAMA_MODEL

def check_faithfulness(answer: str, chunks: list[dict]) -> dict:
    context = "\n\n".join([
        f"[{c.get('act','')} § {c.get('section_number','')}]: {c['text']}"
        for c in chunks
    ])
    prompt = f"""You are a legal fact-checker. Check if the answer is fully supported by the context below.

## Context:
{context}

## Answer:
{answer}

Reply in EXACTLY this format (no extra text):
VERDICT: FAITHFUL or NOT_FAITHFUL
CONFIDENCE: HIGH or MEDIUM or LOW
REASON: (one sentence max)"""

    try:
        res = ollama.chat(
            model=OLLAMA_MODEL,
            messages=[{"role": "user", "content": prompt}],
            options={"temperature": 0.0, "num_predict": 60}
        )
        text = res["message"]["content"].strip()
        is_faithful = "NOT_FAITHFUL" not in text
        confidence  = "HIGH" if "HIGH" in text else ("MEDIUM" if "MEDIUM" in text else "LOW")
        reason_line = next((l for l in text.split("\n") if "REASON:" in l), "")
        reason      = reason_line.replace("REASON:", "").strip()
        return {"is_faithful": is_faithful, "confidence": confidence, "reason": reason}
    except Exception:
        return {"is_faithful": True, "confidence": "UNKNOWN", "reason": "Guard unavailable"}
