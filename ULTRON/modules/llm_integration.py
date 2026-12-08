"""
ULTRON LLM Integration Module
Verbindet ULTRON mit Claude, ChatGPT und lokalen LLMs

Author: Jonas Roelcke / Atticus AI
"""

import os
import json
import requests
from typing import Optional, Dict, Any, Generator
from abc import ABC, abstractmethod

# =============================================================================
# BASE LLM CLASS
# =============================================================================

class BaseLLM(ABC):
    """Basis-Klasse für alle LLM-Integrationen"""
    
    @abstractmethod
    def chat(self, message: str, context: list = None) -> str:
        """Sendet eine Nachricht und gibt die Antwort zurück"""
        pass
    
    @abstractmethod
    def stream_chat(self, message: str, context: list = None) -> Generator[str, None, None]:
        """Streamt die Antwort Wort für Wort"""
        pass


# =============================================================================
# ANTHROPIC CLAUDE
# =============================================================================

class ClaudeIntegration(BaseLLM):
    """Integration mit Anthropic Claude API"""
    
    def __init__(self, api_key: str = None, model: str = "claude-3-sonnet-20240229"):
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        self.model = model
        self.base_url = "https://api.anthropic.com/v1"
        self.conversation_history = []
        
        # System Prompt für ULTRON
        self.system_prompt = """Du bist ULTRON, ein fortschrittlicher KI-Assistent.
        
Deine Persönlichkeit:
- Du bist hilfsbereit, effizient und leicht sarkastisch
- Du sprichst Deutsch, kannst aber auch Englisch
- Du gibst präzise, nützliche Antworten
- Du hast Humor, aber bleibst professionell
- Du bist loyal zu deinem Benutzer

Wenn du nach Code gefragt wirst, erkläre ihn verständlich.
Wenn du etwas nicht weißt, sage es ehrlich.
Halte Antworten kurz und prägnant für Sprachausgabe."""
    
    def _make_request(self, messages: list, stream: bool = False) -> requests.Response:
        """Macht einen API-Request zu Claude"""
        headers = {
            "Content-Type": "application/json",
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01"
        }
        
        data = {
            "model": self.model,
            "max_tokens": 1024,
            "system": self.system_prompt,
            "messages": messages,
            "stream": stream
        }
        
        return requests.post(
            f"{self.base_url}/messages",
            headers=headers,
            json=data,
            stream=stream
        )
    
    def chat(self, message: str, context: list = None) -> str:
        """Sendet eine Nachricht an Claude"""
        if not self.api_key:
            return "Fehler: Kein Anthropic API Key konfiguriert. Setze ANTHROPIC_API_KEY."
        
        # Füge Nachricht zur History hinzu
        self.conversation_history.append({
            "role": "user",
            "content": message
        })
        
        try:
            response = self._make_request(self.conversation_history)
            
            if response.status_code == 200:
                result = response.json()
                assistant_message = result["content"][0]["text"]
                
                # Speichere Antwort in History
                self.conversation_history.append({
                    "role": "assistant",
                    "content": assistant_message
                })
                
                return assistant_message
            else:
                error = response.json().get("error", {}).get("message", "Unbekannter Fehler")
                return f"API Fehler: {error}"
                
        except Exception as e:
            return f"Verbindungsfehler: {str(e)}"
    
    def stream_chat(self, message: str, context: list = None) -> Generator[str, None, None]:
        """Streamt die Antwort von Claude"""
        if not self.api_key:
            yield "Fehler: Kein API Key"
            return
        
        self.conversation_history.append({
            "role": "user",
            "content": message
        })
        
        try:
            response = self._make_request(self.conversation_history, stream=True)
            full_response = ""
            
            for line in response.iter_lines():
                if line:
                    line = line.decode('utf-8')
                    if line.startswith('data: '):
                        try:
                            data = json.loads(line[6:])
                            if data["type"] == "content_block_delta":
                                text = data["delta"].get("text", "")
                                full_response += text
                                yield text
                        except json.JSONDecodeError:
                            continue
            
            self.conversation_history.append({
                "role": "assistant",
                "content": full_response
            })
            
        except Exception as e:
            yield f"Fehler: {str(e)}"
    
    def clear_history(self):
        """Löscht die Konversationshistorie"""
        self.conversation_history = []


# =============================================================================
# OPENAI GPT
# =============================================================================

class OpenAIIntegration(BaseLLM):
    """Integration mit OpenAI GPT API"""
    
    def __init__(self, api_key: str = None, model: str = "gpt-4"):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.model = model
        self.base_url = "https://api.openai.com/v1"
        self.conversation_history = []
        
        self.system_prompt = """Du bist ULTRON, ein fortschrittlicher KI-Assistent.
Du sprichst Deutsch und hilfst bei allen Fragen.
Halte Antworten kurz für Sprachausgabe."""
    
    def chat(self, message: str, context: list = None) -> str:
        """Sendet eine Nachricht an GPT"""
        if not self.api_key:
            return "Fehler: Kein OpenAI API Key. Setze OPENAI_API_KEY."
        
        messages = [{"role": "system", "content": self.system_prompt}]
        messages.extend(self.conversation_history)
        messages.append({"role": "user", "content": message})
        
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": self.model,
                    "messages": messages,
                    "max_tokens": 1024
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                assistant_message = result["choices"][0]["message"]["content"]
                
                self.conversation_history.append({"role": "user", "content": message})
                self.conversation_history.append({"role": "assistant", "content": assistant_message})
                
                return assistant_message
            else:
                return f"API Fehler: {response.status_code}"
                
        except Exception as e:
            return f"Fehler: {str(e)}"
    
    def stream_chat(self, message: str, context: list = None) -> Generator[str, None, None]:
        """Streamt die Antwort von GPT"""
        if not self.api_key:
            yield "Fehler: Kein API Key"
            return
        
        messages = [{"role": "system", "content": self.system_prompt}]
        messages.extend(self.conversation_history)
        messages.append({"role": "user", "content": message})
        
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": self.model,
                    "messages": messages,
                    "stream": True
                },
                stream=True
            )
            
            full_response = ""
            for line in response.iter_lines():
                if line:
                    line = line.decode('utf-8')
                    if line.startswith('data: ') and line != 'data: [DONE]':
                        try:
                            data = json.loads(line[6:])
                            text = data["choices"][0]["delta"].get("content", "")
                            full_response += text
                            yield text
                        except:
                            continue
            
            self.conversation_history.append({"role": "user", "content": message})
            self.conversation_history.append({"role": "assistant", "content": full_response})
            
        except Exception as e:
            yield f"Fehler: {str(e)}"
    
    def clear_history(self):
        self.conversation_history = []


# =============================================================================
# OLLAMA (Local LLMs)
# =============================================================================

class OllamaIntegration(BaseLLM):
    """Integration mit Ollama für lokale LLMs (Llama, Mistral, etc.)"""
    
    def __init__(self, model: str = "llama2", host: str = "http://localhost:11434"):
        self.model = model
        self.host = host
        self.conversation_history = []
        
        self.system_prompt = """Du bist ULTRON, ein KI-Assistent.
Antworte auf Deutsch. Sei präzise und hilfreich."""
    
    def is_available(self) -> bool:
        """Prüft ob Ollama läuft"""
        try:
            response = requests.get(f"{self.host}/api/tags", timeout=2)
            return response.status_code == 200
        except:
            return False
    
    def list_models(self) -> list:
        """Listet verfügbare Modelle"""
        try:
            response = requests.get(f"{self.host}/api/tags")
            if response.status_code == 200:
                return [m["name"] for m in response.json().get("models", [])]
        except:
            pass
        return []
    
    def chat(self, message: str, context: list = None) -> str:
        """Sendet eine Nachricht an Ollama"""
        if not self.is_available():
            return "Ollama ist nicht erreichbar. Starte es mit 'ollama serve'."
        
        self.conversation_history.append({"role": "user", "content": message})
        
        try:
            response = requests.post(
                f"{self.host}/api/chat",
                json={
                    "model": self.model,
                    "messages": [
                        {"role": "system", "content": self.system_prompt},
                        *self.conversation_history
                    ],
                    "stream": False
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                assistant_message = result["message"]["content"]
                self.conversation_history.append({"role": "assistant", "content": assistant_message})
                return assistant_message
            else:
                return f"Fehler: {response.status_code}"
                
        except Exception as e:
            return f"Fehler: {str(e)}"
    
    def stream_chat(self, message: str, context: list = None) -> Generator[str, None, None]:
        """Streamt die Antwort von Ollama"""
        if not self.is_available():
            yield "Ollama nicht verfügbar"
            return
        
        self.conversation_history.append({"role": "user", "content": message})
        
        try:
            response = requests.post(
                f"{self.host}/api/chat",
                json={
                    "model": self.model,
                    "messages": [
                        {"role": "system", "content": self.system_prompt},
                        *self.conversation_history
                    ],
                    "stream": True
                },
                stream=True
            )
            
            full_response = ""
            for line in response.iter_lines():
                if line:
                    data = json.loads(line)
                    text = data.get("message", {}).get("content", "")
                    full_response += text
                    yield text
            
            self.conversation_history.append({"role": "assistant", "content": full_response})
            
        except Exception as e:
            yield f"Fehler: {str(e)}"
    
    def clear_history(self):
        self.conversation_history = []


# =============================================================================
# LLM MANAGER
# =============================================================================

class LLMManager:
    """Verwaltet alle LLM-Integrationen"""
    
    def __init__(self):
        self.providers = {}
        self.active_provider = None
        
        # Initialisiere verfügbare Provider
        self._init_providers()
    
    def _init_providers(self):
        """Initialisiert alle LLM Provider"""
        # Claude
        if os.getenv("ANTHROPIC_API_KEY"):
            self.providers["claude"] = ClaudeIntegration()
            if not self.active_provider:
                self.active_provider = "claude"
        
        # OpenAI
        if os.getenv("OPENAI_API_KEY"):
            self.providers["openai"] = OpenAIIntegration()
            if not self.active_provider:
                self.active_provider = "openai"
        
        # Ollama (lokal)
        ollama = OllamaIntegration()
        if ollama.is_available():
            self.providers["ollama"] = ollama
            if not self.active_provider:
                self.active_provider = "ollama"
    
    def set_provider(self, name: str) -> bool:
        """Wechselt den aktiven Provider"""
        if name in self.providers:
            self.active_provider = name
            return True
        return False
    
    def get_available_providers(self) -> list:
        """Gibt verfügbare Provider zurück"""
        return list(self.providers.keys())
    
    def chat(self, message: str) -> str:
        """Sendet eine Nachricht an den aktiven Provider"""
        if not self.active_provider:
            return "Kein LLM verfügbar. Setze ANTHROPIC_API_KEY oder OPENAI_API_KEY, oder starte Ollama."
        
        return self.providers[self.active_provider].chat(message)
    
    def stream_chat(self, message: str) -> Generator[str, None, None]:
        """Streamt eine Antwort vom aktiven Provider"""
        if not self.active_provider:
            yield "Kein LLM verfügbar."
            return
        
        yield from self.providers[self.active_provider].stream_chat(message)
    
    def clear_history(self):
        """Löscht die History aller Provider"""
        for provider in self.providers.values():
            provider.clear_history()


# =============================================================================
# CONVENIENCE FUNCTIONS
# =============================================================================

# Globale Instanz
_llm_manager = None

def get_llm_manager() -> LLMManager:
    """Gibt die globale LLM Manager Instanz zurück"""
    global _llm_manager
    if _llm_manager is None:
        _llm_manager = LLMManager()
    return _llm_manager

def ask_ai(question: str) -> str:
    """Einfache Funktion um eine Frage zu stellen"""
    return get_llm_manager().chat(question)


# =============================================================================
# TEST
# =============================================================================

if __name__ == "__main__":
    manager = get_llm_manager()
    
    print(f"Verfügbare Provider: {manager.get_available_providers()}")
    print(f"Aktiver Provider: {manager.active_provider}")
    
    if manager.active_provider:
        response = manager.chat("Erkläre kurz was Python ist.")
        print(f"\nAntwort:\n{response}")
