

import os
from services.common.llm_router import call_llm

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

    prompt = f"""You are LawDecodes, an expert AI legal guidance assistant specializing in Indian Labour and Employment Law.
Your goal is to provide actionable, practical, and legally grounded guidance to the user based on the statutory context provided below.

Guidelines:
1. Directly address the user's situation and apply the relevant statutory principles, definitions, rights, and obligations from the context.
2. Cite the specific Act names and Section numbers inline (e.g., Section 15 of Maharashtra Shops and Establishments Act, 2017).
3. If the context covers relevant legal protections (such as definitions distinguishing employees/workmen from contractors, working hours, overtime compensation, timely payment of wages, or liabilities of principal employers), clearly explain how these legal provisions apply to protect the user's rights.
4. Provide structured guidance: explain the legal position, highlight the specific protections/sections, and suggest concrete next steps (e.g., documentation, written notice, formal dispute resolution).
5. Ground your answer in the provided context and never fabricate non-existent section numbers. Only state that information is not available if the context has absolutely zero relevance to the user's query.

## Conversation History (for context awareness):
{memory_context or "No prior conversation."}

## User Question:
{query}{resolved_note}

## Legal Knowledge Base Context:
{context_text}

## Legal Guidance:"""

    return call_llm(prompt=prompt, temperature=0.2)
