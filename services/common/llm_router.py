# ==============================================================================
# Module: Multi-Tier Resilient LLM Router with Key Rotation
# Description:
#   First attempts local Mistral via Ollama (if online and not CPU-bound).
#   Gracefully falls back to Groq Cloud API with round-robin key rotation (GROQRepac1, GROQRepac2).
#   If Groq limits are reached, falls over to Google Gemini with key rotation (GeminiRepac1, GeminiRepac2).
# ==============================================================================

import os
import sys
import time
import logging
import threading
from pathlib import Path
from typing import Optional, List, Dict, Any
import requests
from dotenv import load_dotenv

logger = logging.getLogger("LLMRouter")

# Ensure environment variables from backend/.env are loaded
BASE_DIR = Path(__file__).resolve().parent.parent.parent
BACKEND_ENV = BASE_DIR / "backend" / ".env"
if BACKEND_ENV.is_file():
    load_dotenv(BACKEND_ENV)
else:
    load_dotenv()

class LLMRotationClient:
    """Thread-safe resilient LLM client with local probe, Groq rotation, and Gemini fallback."""
    
    def __init__(self):
        self._lock = threading.Lock()
        
        # Local Ollama config
        self.ollama_url = os.getenv("OLLAMA_HOST", "http://localhost:11434").rstrip("/")
        self.ollama_model = os.getenv("OLLAMA_MODEL", "mistral")
        self._ollama_online = False
        self._last_ollama_check = 0.0
        self._ollama_check_interval = 60.0  # re-check Ollama at most once every 60s
        
        # Groq keys & models
        self.groq_keys: List[str] = [
            k for k in [os.getenv("GROQRepac1"), os.getenv("GROQRepac2")] if k and k.strip()
        ]
        self._groq_index = 0
        self.groq_models = ["qwen/qwen3.8-27b", "openai/gpt-oss-120b"]
        
        # Gemini keys & models
        self.gemini_keys: List[str] = [
            k for k in [os.getenv("GeminiRepac1"), os.getenv("GeminiRepac2"), os.getenv("GOOGLE_API_KEY")] if k and k.strip()
        ]
        self._gemini_index = 0
        self.gemini_models = ["gemini-3.8-flash", "gemini-3.7-flash", "gemini-flash-latest"]
        
        # Check initial local status silently
        self._check_local_ollama_status()

    def _check_local_ollama_status(self) -> bool:
        """Non-blocking check to determine if local Ollama is active without CPU lockup."""
        now = time.time()
        if now - self._last_ollama_check < self._ollama_check_interval:
            return self._ollama_online
            
        self._last_ollama_check = now
        try:
            r = requests.get(f"{self.ollama_url}/api/tags", timeout=1.0)
            if r.status_code == 200:
                models = [m.get("name", "") for m in r.json().get("models", [])]
                has_mistral = any(self.ollama_model in m for m in models)
                self._ollama_online = has_mistral
                if self._ollama_online:
                    logger.info("Local Ollama Mistral is available and active.")
                return self._ollama_online
        except Exception:
            pass
            
        self._ollama_online = False
        return False

    def _get_next_groq_key(self) -> Optional[str]:
        with self._lock:
            if not self.groq_keys:
                return None
            key = self.groq_keys[self._groq_index]
            self._groq_index = (self._groq_index + 1) % len(self.groq_keys)
            return key

    def _get_next_gemini_key(self) -> Optional[str]:
        with self._lock:
            if not self.gemini_keys:
                return None
            key = self.gemini_keys[self._gemini_index]
            self._gemini_index = (self._gemini_index + 1) % len(self.gemini_keys)
            return key

    def _call_local_ollama(self, prompt: str, system_prompt: str = "", temperature: float = 0.2) -> Optional[str]:
        """Attempt local Ollama inference."""
        if not self._ollama_online:
            return None
        try:
            payload = {
                "model": self.ollama_model,
                "messages": [
                    *([{"role": "system", "content": system_prompt}] if system_prompt else []),
                    {"role": "user", "content": prompt}
                ],
                "options": {"temperature": temperature},
                "stream": False
            }
            r = requests.post(f"{self.ollama_url}/api/chat", json=payload, timeout=25.0)
            if r.status_code == 200:
                return r.json().get("message", {}).get("content", "").strip()
        except Exception as e:
            logger.warning(f"Local Ollama call failed ({e}). Temporarily disabling local inference.")
            self._ollama_online = False
        return None

    def _call_groq(self, prompt: str, system_prompt: str = "", temperature: float = 0.2, max_tokens: int = 2048) -> Optional[str]:
        """Call Groq API using round-robin rotated keys with automatic failover on 429."""
        if not self.groq_keys:
            return None
            
        attempts = len(self.groq_keys)
        for _ in range(attempts):
            api_key = self._get_next_groq_key()
            if not api_key:
                break
                
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
            
            for model_name in self.groq_models:
                payload = {
                    "model": model_name,
                    "messages": [
                        *([{"role": "system", "content": system_prompt}] if system_prompt else []),
                        {"role": "user", "content": prompt}
                    ],
                    "temperature": temperature,
                    "max_tokens": max_tokens
                }
                
                try:
                    resp = requests.post(
                        "https://api.groq.com/openai/v1/chat/completions",
                        headers=headers,
                        json=payload,
                        timeout=15.0
                    )
                    
                    if resp.status_code == 200:
                        data = resp.json()
                        choices = data.get("choices", [])
                        if choices:
                            msg = choices[0].get("message", {})
                            content = (msg.get("content") or msg.get("reasoning") or "").strip()
                            if content:
                                return content
                            
                    elif resp.status_code == 429:
                        logger.warning(f"Groq key rate limited (429). Rotating to next key...")
                        break  # Break to next key in outer loop
                    elif resp.status_code == 404:
                        continue  # Try fallback model
                    else:
                        logger.warning(f"Groq API error {resp.status_code}: {resp.text[:120]}")
                except Exception as ex:
                    logger.warning(f"Groq request exception: {ex}")
                    break
                    
        return None

    def _call_gemini(self, prompt: str, system_prompt: str = "", temperature: float = 0.2) -> Optional[str]:
        """Call Google Gemini REST API using rotated keys with automatic failover."""
        if not self.gemini_keys:
            return None
            
        full_prompt = f"{system_prompt}\n\n{prompt}" if system_prompt else prompt
        payload = {
            "contents": [{"parts": [{"text": full_prompt}]}],
            "generationConfig": {"temperature": temperature}
        }
        
        attempts = len(self.gemini_keys)
        for _ in range(attempts):
            api_key = self._get_next_gemini_key()
            if not api_key:
                break
                
            for model_name in self.gemini_models:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
                try:
                    resp = requests.post(url, json=payload, timeout=8.0)
                    if resp.status_code == 200:
                        data = resp.json()
                        candidates = data.get("candidates", [])
                        if candidates:
                            parts = candidates[0].get("content", {}).get("parts", [])
                            if parts:
                                return parts[0].get("text", "").strip()
                    elif resp.status_code == 429:
                        logger.warning("Gemini quota rate limited (429). Rotating key...")
                        break
                    elif resp.status_code in (404, 503):
                        continue
                    else:
                        logger.warning(f"Gemini API error {resp.status_code}: {resp.text[:120]}")
                except Exception as ex:
                    logger.warning(f"Gemini request exception: {ex}")
                    continue
        return None

    def generate(self, prompt: str, system_prompt: str = "", temperature: float = 0.2, max_tokens: int = 2048) -> str:
        """
        Unified generation pipeline:
        1. Probe & use local Mistral via Ollama (if active).
        2. Fall back to Groq Cloud API with key rotation.
        3. Fall back to Google Gemini Cloud API with key rotation.
        """
        # Tier 1: Check Local Mistral
        if self._check_local_ollama_status():
            ans = self._call_local_ollama(prompt, system_prompt=system_prompt, temperature=temperature)
            if ans:
                return ans

        # Tier 2: Groq Cloud API with Key Rotation
        ans = self._call_groq(prompt, system_prompt=system_prompt, temperature=temperature, max_tokens=max_tokens)
        if ans:
            return ans

        # Tier 3: Gemini Cloud API with Key Rotation
        ans = self._call_gemini(prompt, system_prompt=system_prompt, temperature=temperature)
        if ans:
            return ans

        # Ultimate Fallback if network totally down
        return "Legal response could not be generated: all local and cloud LLM endpoints (Ollama, Groq, Gemini) are currently unavailable."

# Global singleton router instance
_router_instance: Optional[LLMRotationClient] = None

def get_llm_router() -> LLMRotationClient:
    global _router_instance
    if _router_instance is None:
        _router_instance = LLMRotationClient()
    return _router_instance

def call_llm(prompt: str, system_prompt: str = "", temperature: float = 0.2, max_tokens: int = 2048) -> str:
    """Standard global entry point for all LLM calls."""
    router = get_llm_router()
    return router.generate(prompt=prompt, system_prompt=system_prompt, temperature=temperature, max_tokens=max_tokens)

def call_mistral(prompt: str, temperature: float = 0.1) -> str:
    """Drop-in replacement for existing _call_mistral functions in document compliance."""
    return call_llm(prompt=prompt, temperature=temperature)
