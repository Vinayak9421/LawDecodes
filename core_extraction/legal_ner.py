import spacy
import re
from typing import Dict, List, Tuple
from dataclasses import dataclass

@dataclass
class LegalEntity:
    """Represents a legal entity with context"""
    text: str
    label: str
    start: int
    end: int
    confidence: float = 1.0

class LegalNER:
    """Enhanced NER for legal documents"""
    
    def __init__(self):
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except Exception:
            try:
                self.nlp = spacy.blank("en")
            except Exception:
                self.nlp = None
        
        self.legal_patterns = {
            'STATUTE': [
                r'Section\s+\d+(?:\.\d+)*',
                r'Clause\s+\d+(?:\.\d+)*',
                r'Article\s+\d+(?:\.\d+)*',
                r'§\s*\d+(?:\.\d+)*'
            ],
            'LEGAL_DATE': [
                r'\b\d{4}-\d{2}-\d{2}\b',
                r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b',
                r'(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4}'
            ],
            'MONEY': [
                r'\$[\d,]+(?:\.\d{2})?',
                r'\b\d+(?:,\d{3})*(?:\.\d{2})?\s*(?:dollars?|USD)\b'
            ],
            'LEGAL_REFERENCE': [
                r'(?:Exhibit|Schedule|Appendix|Attachment)\s+[A-Z]\b',
                r'(?:Schedule|Exhibit)\s+\d+\b'
            ],
            'CONTRACT_PARTY': [
                r'(?:Client|Contractor|Company|Licensor|Licensee|Vendor|Supplier|Provider)\b',
                r'(?:"[^"]+"|\'[^\']+\')(?:\s+(?:Inc\.|LLC|Corp\.|Corporation|Ltd\.))?'
            ]

        }
    
    def extract_entities(self, text: str) -> Dict[str, List[LegalEntity]]:
        """Extract both spaCy and custom legal entities"""
        doc_ents = []
        if self.nlp:
            try:
                doc = self.nlp(text)
                doc_ents = doc.ents
            except Exception:
                doc_ents = []

        entities = {
            'PERSON': [],
            'ORG': [],
            'DATE': [],
            'MONEY': [],
            'STATUTE': [],
            'LEGAL_DATE': [],
            'LEGAL_REFERENCE': [],
            'CONTRACT_PARTY': [],
            'GPE': [],
            'LAW': []
        }
        
        for ent in doc_ents:
            if ent.label_ in entities:
                legal_entity = LegalEntity(
                    text=ent.text,
                    label=ent.label_,
                    start=ent.start_char,
                    end=ent.end_char,
                    confidence=0.9
                )
                entities[ent.label_].append(legal_entity)
        
        for label, patterns in self.legal_patterns.items():
            for pattern in patterns:
                matches = re.finditer(pattern, text, re.IGNORECASE)
                for match in matches:
                    legal_entity = LegalEntity(
                        text=match.group(),
                        label=label,
                        start=match.start(),
                        end=match.end(),
                        confidence=0.95
                    )
                    if label not in entities:
                        entities[label] = []
                    entities[label].append(legal_entity)
        
        return entities
    
    def create_entity_summary(self, entities: Dict[str, List[LegalEntity]]) -> str:
        """Create a structured summary of extracted entities"""
        summary_parts = []
        
        for label, entity_list in entities.items():
            if entity_list:
                unique_entities = list(set([e.text for e in entity_list]))
                summary_parts.append(f"{label}: {', '.join(unique_entities)}")
        
        return " | ".join(summary_parts) if summary_parts else "No key entities identified"
    
    def enhance_text_with_entities(self, text: str) -> Tuple[str, str]:
        """Add entity information to text for better summarization"""
        entities = self.extract_entities(text)
        entity_summary = self.create_entity_summary(entities)
        
        enhanced_text = f"Key Legal Entities: {entity_summary}\n\nDocument Text: {text}"
        
        return enhanced_text, entity_summary


