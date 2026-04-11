# from src.config import CHUNK_SIZE, CHUNK_OVERLAP

# def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
#     words = text.split()
#     chunks = []
#     start = 0
#     while start < len(words):
#         end = start + chunk_size
#         chunks.append(" ".join(words[start:end]))
#         start += chunk_size - overlap
#     return chunks

# def chunk_docs(docs: list[dict]) -> list[dict]:
#     chunked = []
#     for doc in docs:
#         # Append keywords to text so BM25 benefits from them
#         enriched_text = doc["content"] + " " + " ".join(doc.get("keywords", []))
#         chunks = chunk_text(enriched_text)

#         for i, chunk in enumerate(chunks):
#             chunked.append({
#                 "chunk_id":                  f"{doc['id']}_chunk_{i}",
#                 "source_id":                 doc["id"],
#                 "source_file":               doc["source_file"],
#                 "act":                       doc["act"],
#                 "section_number":            doc["section_number"],
#                 "title":                     doc["title"],
#                 "keywords":                  doc["keywords"],
#                 "document_types_applicable": doc["document_types_applicable"],
#                 "text":                      chunk,
#                 "chunk_index":               i
#             })
#     return chunked


from src.config import CHUNK_SIZE, CHUNK_OVERLAP

def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    words = text.split()
    # If section fits in 1.5x chunk window, keep it whole — never split legal clauses
    if len(words) <= int(chunk_size * 1.5):
        return [text]
    chunks = []
    start = 0
    while start < len(words):
        chunks.append(" ".join(words[start:start + chunk_size]))
        start += chunk_size - overlap
    return chunks

def chunk_docs(docs: list[dict]) -> list[dict]:
    chunked = []
    for doc in docs:
        # Keywords appended so BM25 benefits from them
        enriched = doc["content"] + " " + " ".join(doc.get("keywords", []))
        chunks = chunk_text(enriched)
        for i, chunk in enumerate(chunks):
            chunked.append({
                "chunk_id":                  f"{doc['id']}_chunk_{i}",
                "source_id":                 doc["id"],
                "source_file":               doc["source_file"],
                "act":                       doc["act"],
                "section_number":            doc["section_number"],
                "title":                     doc["title"],
                "keywords":                  doc["keywords"],
                "document_types_applicable": doc["document_types_applicable"],
                "text":                      chunk,
                "chunk_index":               i
            })
    return chunked
