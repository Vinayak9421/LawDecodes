# from src.retriever import hybrid_search
# from src.generator import generate_answer
# from src.memory import ConversationMemory
# from rich.console import Console
# from rich.panel import Panel
# from rich.table import Table

# console = Console()
# memory = ConversationMemory()

# def display_sources(chunks: list[dict]):
#     table = Table(title="📚 Retrieved Sources", show_lines=True)
#     table.add_column("Source File", style="cyan")
#     table.add_column("Act", style="white")
#     table.add_column("Section", style="yellow")
#     table.add_column("Title", style="green")
#     table.add_column("Semantic Score", style="magenta")
#     table.add_column("Keyword Score", style="blue")
#     table.add_column("Fusion Score", style="bold red")

#     for c in chunks:
#         table.add_row(
#             c["source_file"], c.get("act", ""),
#             c.get("section_number", ""), c["title"],
#             str(c["semantic_score"]), str(c["keyword_score"]),
#             str(c["fusion_score"])
#         )
#     console.print(table)

# if __name__ == "__main__":
#     console.print(Panel("🤖 Local RAG System — Mistral + FAISS + BM25", style="bold blue"))
#     console.print("Type [bold]'exit'[/bold] to quit | [bold]'clear'[/bold] to reset memory\n")

#     while True:
#         query = console.input("[bold green]You:[/bold green] ").strip()
#         if not query:
#             continue
#         if query.lower() == "exit":
#             break
#         if query.lower() == "clear":
#             memory.clear()
#             console.print("[yellow]🔄 Conversation memory cleared.[/yellow]\n")
#             continue

#         chunks = hybrid_search(query, top_k=5)

#         # ✅ Guard: No relevant chunks found
#         if not chunks:
#             console.print(Panel(
#                 "I'm a legal knowledge assistant. I can only answer questions related to the acts and sections in my knowledge base.\n"
#                 "Try asking something like: [italic]'What is the payment mode for wages?'[/italic]",
#                 title="⚠️ Out of Scope", style="bold yellow"
#             ))
#             continue

#         display_sources(chunks)
#         memory.add("user", query)
#         answer = generate_answer(query, chunks, memory.get_context_string())
#         memory.add("assistant", answer)

#         console.print(Panel(answer, title="🤖 Mistral", style="bold green"))



from src.retriever          import hybrid_search
from src.reranker           import rerank
from src.generator          import generate_answer
from src.memory             import ConversationMemory
from src.cache              import SemanticCache
from src.graph_rag          import graph_expand
from src.query_expander     import resolve_and_expand
from src.hallucination_guard import check_faithfulness
from rich.console           import Console
from rich.panel             import Panel
from rich.table             import Table

console = Console()
memory  = ConversationMemory()
cache   = SemanticCache()

MULTI_HOP_TRIGGERS = [
    "override", "conflict", "both acts", "compared to",
    "difference between", "which act", "cross", "refer",
    "does it apply", "amendment", "repeal"
]

def is_multi_hop(query: str) -> bool:
    q = query.lower()
    return any(t in q for t in MULTI_HOP_TRIGGERS)

def display_sources(chunks: list[dict]):
    table = Table(title="📚 Retrieved Sources", show_lines=True)
    table.add_column("Source File",  style="cyan",        max_width=25)
    table.add_column("Act",          style="white",       max_width=20)
    table.add_column("§",            style="yellow",      max_width=6)
    table.add_column("Title",        style="green",       max_width=30)
    table.add_column("Via",          style="magenta",     max_width=10)
    table.add_column("Semantic",     style="blue",        max_width=10)
    table.add_column("BM25",         style="blue",        max_width=8)
    table.add_column("Rerank",       style="bold red",    max_width=8)

    for c in chunks:
        table.add_row(
            c.get("source_file", ""),
            c.get("act", ""),
            c.get("section_number", ""),
            c.get("title", ""),
            c.get("retrieval_type", "hybrid"),
            str(c.get("semantic_score", "-")),
            str(c.get("keyword_score", "-")),
            str(c.get("rerank_score", "-"))
        )
    console.print(table)

def display_guard(result: dict):
    color  = "green" if result["is_faithful"] else "bold red"
    icon   = "✅" if result["is_faithful"] else "⚠️ "
    status = "FAITHFUL" if result["is_faithful"] else "NOT FAITHFUL"
    console.print(
        f"{icon} Hallucination Guard: [{color}]{status}[/{color}] "
        f"(conf: {result['confidence']}) — {result['reason']}"
    )

if __name__ == "__main__":
    console.print(Panel(
        "⚖️  LawDecodes — Mistral + RAG + CAG + Graph RAG\n"
        "[dim]Commands: 'exit' | 'clear' (reset memory) | 'cache' (stats)[/dim]",
        style="bold blue"
    ))

    while True:
        query = console.input("\n[bold green]You:[/bold green] ").strip()
        if not query: continue

        # ── Commands ──────────────────────────────────────────────────
        if query.lower() == "exit":
            break
        if query.lower() == "clear":
            memory.clear()
            console.print("[yellow]🔄 Memory and entity context cleared.[/yellow]")
            continue
        if query.lower() == "cache":
            stats = cache.stats()
            console.print(f"[cyan]Cache entries: {stats['total_cached']} | "
                          f"Total hits: {stats['total_hits']}[/cyan]")
            for q, h in stats["top_queries"]:
                console.print(f"  [{h} hits] {q}")
            continue

        # ── Step 1: CAG — Semantic Cache Lookup ───────────────────────
        cached_ans, cached_src, sim = cache.lookup(query)
        if cached_ans:
            console.print(f"[bold yellow]⚡ Cache Hit  (similarity: {sim})[/bold yellow]")
            if cached_src:
                display_sources(cached_src)
            console.print(Panel(cached_ans, title="🤖 Mistral  [dim](from cache)[/dim]", style="bold cyan"))
            memory.add("user", query)
            memory.add("assistant", cached_ans)
            continue

        # ── Step 2: Context-Aware Query Expansion ─────────────────────
        expanded = resolve_and_expand(query, memory)
        if expanded != query:
            console.print(f"[dim]🔍 Resolved query: \"{expanded}\"[/dim]")

        # ── Step 3: Hybrid RAG Retrieval (on expanded query) ──────────
        chunks = hybrid_search(expanded, top_k=8)
        if not chunks:
            console.print(Panel(
                "Your question is outside the scope of my legal knowledge base.\n"
                "Try asking about a specific act, section, or legal provision.",
                title="⚠️ Out of Scope", style="yellow"
            ))
            continue

        # ── Step 4: Graph RAG Expansion (for multi-hop queries) ───────
        if is_multi_hop(expanded):
            console.print("[bold magenta]🕸️  Multi-hop detected — expanding via Graph RAG...[/bold magenta]")
            seed_ids   = list({c["source_id"] for c in chunks})
            graph_hits = graph_expand(seed_ids, hops=2)
            existing   = {c["source_id"] for c in chunks}
            chunks    += [g for g in graph_hits if g["source_id"] not in existing]

        # ── Step 5: Cross-Encoder Reranking ───────────────────────────
        chunks = rerank(expanded, chunks, top_k=4)
        display_sources(chunks)

        # ── Step 6: Update Entity Context (for future follow-ups) ─────
        memory.update_entities(chunks)

        # ── Step 7: Generate Answer ───────────────────────────────────
        memory.add("user", query)
        answer = generate_answer(query, chunks, memory.get_context_string(), expanded)
        memory.add("assistant", answer)

        # ── Step 8: Hallucination Guard ───────────────────────────────
        guard  = check_faithfulness(answer, chunks)
        display_guard(guard)

        # ── Step 9: Cache (only if faithful) ──────────────────────────
        if guard["is_faithful"]:
            cache.save_entry(query, answer, chunks)

        console.print(Panel(answer, title="🤖 Mistral", style="bold green"))
