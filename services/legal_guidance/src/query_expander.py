from services.common.llm_router import call_llm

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
        prompt = f"""You are an expert in Indian Labour, Employment, and Industrial Law.
Rewrite the following user situation as a focused legal search query using relevant Indian statutory concepts and terminology (e.g. workman definition, contract labour, overtime wages, employment misclassification, principal employer liability).
Return ONLY the rewritten search query. No markdown, no explanation, no prefixes.

User Query: {query}
Rewritten Search Query:"""
    else:
        prompt = f"""You are an expert in Indian Labour, Employment, and Industrial Law resolving a conversational query into a standalone legal search query.

## Conversation History:
{conv_ctx or "None"}

## Recently Discussed Entities:
{entity_ctx or "None"}

## Current User Query:
{query}

Instructions:
- If query uses vague references ("that act", "it", "the above", "elaborate"), replace them with the actual act/section names from conversation history
- Expand using precise Indian labour law concepts and statutory terminology
- Make the query fully self-contained so it can be searched independently
- Return ONLY the final rewritten search query. No explanation, no prefix.

Rewritten standalone query:"""

    try:
        expanded = call_llm(prompt=prompt, temperature=0.1, max_tokens=100).strip().strip('"\'')
        return expanded if len(expanded) > 5 else query
    except Exception:
        return query
