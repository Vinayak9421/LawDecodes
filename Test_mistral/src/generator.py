

import ollama
from src.config import OLLAMA_MODEL

def generate_answer(query: str, chunks: list[dict], memory_context: str, expanded_query: str = "") -> str:
    context_text = "\n\n".join([
        f"[{c.get('act','')} | Section {c.get('section_number','')} — {c['title']} | {c['source_file']}]\n{c['text']}"
        for c in chunks
    ])

    resolved_note = (
        f"\n(Interpreted as: \"{expanded_query}\")" 
        if expanded_query and expanded_query.strip().lower() != query.strip().lower() 
        else ""
    )

    prompt = f"""You are LawDecodes, a precise legal guidance assistant for Indian labour law.
Answer ONLY from the provided legal context. Cite section numbers inline.
If the answer isn't in the context, say: "This information is not available in my current knowledge base."
Never fabricate section numbers, clauses, or legal interpretations.

## Conversation History (for context awareness):
{memory_context or "No prior conversation."}

## User Question:
{query}{resolved_note}

## Legal Knowledge Base Context:
{context_text}

## Answer:"""

    response = ollama.chat(
        model=OLLAMA_MODEL,
        messages=[{"role": "user", "content": prompt}],
        options={"temperature": 0.2}
    )
    return response["message"]["content"]
