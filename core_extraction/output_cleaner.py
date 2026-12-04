import re
from typing import Dict

class SmartOutputCleaner:
    """Cleans and validates model outputs"""
    
    def __init__(self):
        self.malformed_indicators = [
            'Summarize this',
            'Text:',
            'while preserving',
            'section while',
            'key information:'
        ]
    
    def clean_summary_output(self, raw_summary: str, original_text: str) -> Dict:
        """Clean and validate summary output"""
        cleaned_summary = raw_summary.strip()
        confidence = 1.0
        fallback_used = False
        
        if self._is_malformed_output(cleaned_summary, original_text):
            print("⚠️ Detected malformed output, using fallback...")
            cleaned_summary = self._generate_fallback_summary(original_text)
            confidence = 0.6
            fallback_used = True
        
        cleaned_summary = self._apply_post_processing(cleaned_summary)
        
        return {
            'summary': cleaned_summary,
            'confidence': confidence,
            'fallback_used': fallback_used
        }
    
    def _is_malformed_output(self, summary: str, original_text: str) -> bool:
        """Detect if summary output is malformed"""
        summary_lower = summary.lower()
        
        for indicator in self.malformed_indicators:
            if indicator.lower() in summary_lower:
                return True
        
        if len(summary.split()) > len(original_text.split()) * 0.8:
            return True
        
        return False
    
    def _generate_fallback_summary(self, text: str) -> str:
        """Generate fallback extractive summary"""
        sentences = [s.strip() for s in text.split('.') if s.strip()]
        
        if not sentences:
            return "Summary unavailable for this document."
        
        selected_sentences = []
        for sentence in sentences[:5]:
            words = sentence.split()
            if len(words) > 5 and any(keyword in sentence.lower() for keyword in 
                ['section', 'clause', '$', '20', 'shall', 'party']):
                selected_sentences.append(sentence)
            if len(selected_sentences) >= 3:
                break
        
        if not selected_sentences:
            selected_sentences = sentences[:2]
        
        return '. '.join(selected_sentences) + '.'
    
    def _apply_post_processing(self, summary: str) -> str:
        """Apply final cleaning to summary"""
        for artifact in self.malformed_indicators:
            summary = summary.replace(artifact, '')
        
        summary = re.sub(r'\s+', ' ', summary).strip()
        summary = re.sub(r'^\W+', '', summary)
        
        if summary and not summary.endswith(('.', '!', '?')):
            summary += '.'
        
        return summary


