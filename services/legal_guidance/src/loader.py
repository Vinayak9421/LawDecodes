

import json
from pathlib import Path

def load_json_docs(folder: str) -> list[dict]:
    docs = []
    p = Path(folder)
    json_files = list(p.rglob("*.json")) if p.is_dir() else []
    for file in json_files:
        with open(file, "r", encoding="utf-8", errors="replace") as f:
            data = json.load(f)
        sections = data.get("sections", [])
        for section in sections:
            docs.append({
                "id":                        f"{section.get('act', file.stem)}_sec_{section.get('section_number', '?')}",
                "title":                     section.get("section_title", "Untitled"),
                "content":                   section.get("text", ""),
                "act":                       section.get("act", ""),
                "section_number":            section.get("section_number", ""),
                "keywords":                  section.get("keywords", []),
                "document_types_applicable": section.get("document_types_applicable", []),
                "source_file":               file.name
            })
    print(f"   → {len(docs)} sections loaded from '{folder}'")
    return docs
