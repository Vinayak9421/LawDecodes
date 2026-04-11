# import ollama
# from src.config import OLLAMA_MODEL, OLLAMA_HOST


# def generate_answer(query: str, retrieved_chunks: list[dict], memory_context: str) -> str:
#     context_text = "\n\n".join([
#         f"[Source: {c['source_file']} | {c['title']} | Chunk {c['chunk_index']}]\n{c['text']}"
#         for c in retrieved_chunks
#     ])

#     prompt = f"""You are a helpful assistant. Answer ONLY using the provided knowledge base context.
# If the answer is not in the context, say "I don't have that information in my knowledge base."

# ## Conversation History:
# {memory_context if memory_context else "No prior conversation."}

# ## Retrieved Knowledge Base Context:
# {context_text}

# ## Current Question:
# {query}

# ## Answer:"""

#     response = ollama.chat(
#         model="mistral",
#         messages=[{"role": "user", "content": prompt}]
#     )
#     return response["message"]["content"]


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
