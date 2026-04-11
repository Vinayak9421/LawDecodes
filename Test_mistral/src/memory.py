# from src.config import MAX_MEMORY_TURNS

# class ConversationMemory:
#     def __init__(self, max_turns: int = 6):
#         self.history = []
#         self.max_turns = max_turns

#     def add(self, role: str, content: str):
#         self.history.append({"role": role, "content": content})
#         if len(self.history) > self.max_turns * 2:
#             self.history = self.history[-(self.max_turns * 2):]  # keep latest

#     def get_context_string(self) -> str:
#         return "\n".join([f"{m['role'].upper()}: {m['content']}" for m in self.history])

#     def clear(self):
#         self.history = []


from src.config import MAX_MEMORY_TURNS

class ConversationMemory:
    def __init__(self, max_turns: int = MAX_MEMORY_TURNS):
        self.history    = []
        self.max_turns  = max_turns
        self.entity_ctx = {}   # tracks last discussed acts, sections, topics

    def add(self, role: str, content: str):
        self.history.append({"role": role, "content": content})
        if len(self.history) > self.max_turns * 2:
            self.history = self.history[-(self.max_turns * 2):]

    def update_entities(self, chunks: list[dict]):
        """Called after every retrieval to track what was last discussed."""
        if not chunks:
            return
        acts     = list({c.get("act", "") for c in chunks if c.get("act")})
        sections = [c.get("section_number", "") for c in chunks if c.get("section_number")]
        titles   = [c.get("title", "") for c in chunks if c.get("title")]
        if acts:     self.entity_ctx["last_acts"]     = acts
        if sections: self.entity_ctx["last_sections"] = sections[:5]
        if titles:   self.entity_ctx["last_titles"]   = titles[:3]

    def is_followup(self, query: str) -> bool:
        """Detect vague follow-up queries that need context resolution."""
        if not self.history:
            return False
        triggers = [
            "that", "this", "it ", "those", "these",
            "the act", "the section", "same act",
            "elaborate", "more about", "what about",
            "explain further", "continue", "tell me more",
            "and what", "what else", "above", "mentioned",
            "you said", "previous", "last"
        ]
        q = query.lower()
        return any(t in q for t in triggers)

    def get_context_string(self) -> str:
        return "\n".join([f"{m['role'].upper()}: {m['content']}" for m in self.history])

    def get_entity_string(self) -> str:
        if not self.entity_ctx:
            return ""
        parts = []
        if "last_acts"     in self.entity_ctx:
            parts.append(f"Last discussed acts: {', '.join(self.entity_ctx['last_acts'])}")
        if "last_sections" in self.entity_ctx:
            parts.append(f"Last discussed sections: {', '.join(self.entity_ctx['last_sections'])}")
        if "last_titles"   in self.entity_ctx:
            parts.append(f"Last discussed topics: {', '.join(self.entity_ctx['last_titles'])}")
        return "\n".join(parts)

    def clear(self):
        self.history    = []
        self.entity_ctx = {}
