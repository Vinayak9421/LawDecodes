import ollama
from src.config import OLLAMA_MODEL

def resolve_and_expand(query: str, memory) -> str:
    """
    If query is a follow-up: resolve pronouns/references using conversation history.
    Always: expand into legal terminology for better retrieval.
    Returns a standalone, context-enriched query string.
    """
    conv_ctx   = memory.get_context_string()
    entity_ctx = memory.get_entity_string()
    is_followup = memory.is_followup(query)

    if not conv_ctx and not is_followup:
        # No history — just rewrite in legal terms
        prompt = f"""Rewrite this as a precise legal search query using proper legal terminology.
Return ONLY the rewritten query. No explanation.

Query: {query}
Rewritten:"""
    else:
        prompt = f"""You are a legal assistant resolving a conversational query into a standalone legal search query.

## Conversation History:
{conv_ctx or "None"}

## Recently Discussed Entities:
{entity_ctx or "None"}

## Current User Query:
{query}

Instructions:
- If query uses vague references ("that act", "it", "the above", "elaborate"), replace them with the actual act/section names from conversation history
- Expand into precise legal terminology
- Make the query fully self-contained so it can be searched independently
- Return ONLY the final rewritten query. No explanation, no prefix.

Rewritten standalone query:"""

    try:
        response = ollama.chat(
            model=OLLAMA_MODEL,
            messages=[{"role": "user", "content": prompt}],
            options={"temperature": 0.1, "num_predict": 80}
        )
        expanded = response["message"]["content"].strip().strip('"\'')
        return expanded if len(expanded) > 5 else query
    except Exception:
        return query  # safe fallback
