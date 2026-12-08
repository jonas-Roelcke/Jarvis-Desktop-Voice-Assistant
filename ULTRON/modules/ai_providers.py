# -*- coding: utf-8 -*-
"""
ULTRON AI Providers - Multi-Provider AI mit automatischen Fallbacks

Online:  free-claude-code Proxy -> Groq -> OpenRouter -> Gemini
Offline: Ollama -> LM Studio -> GPT4All

Autor: ULTRON Team
"""

import os
import json
import socket
import requests
from typing import Optional, Dict, List, Any
from dataclasses import dataclass
from enum import Enum


class ProviderType(Enum):
    """Kategorien von AI Providern"""
    PROXY = "proxy"           # free-claude-code
    CLOUD = "cloud"           # Groq, OpenRouter, Gemini
    LOCAL = "local"           # Ollama, LM Studio, GPT4All


@dataclass
class AIProvider:
    """Konfiguration fuer einen AI Provider"""
    name: str
    provider_type: ProviderType
    base_url: str
    api_key_env: Optional[str] = None
    model: str = ""
    priority: int = 10  # Niedriger = hoehere Prioritaet
    
    def get_api_key(self) -> Optional[str]:
        if self.api_key_env:
            return os.getenv(self.api_key_env)
        return None


class UltronAI:
    """
    Multi-Provider AI Client fuer ULTRON
    
    Features:
    - Automatische Online/Offline Erkennung
    - Fallback-Kette wenn ein Provider nicht verfuegbar ist
    - Unterstuetzt free-claude-code, Groq, OpenRouter, Gemini, Ollama, etc.
    
    Usage:
        ai = UltronAI()
        antwort = ai.ask("Was ist die Hauptstadt von Deutschland?")
    """
    
    # Standard Provider Konfiguration
    DEFAULT_PROVIDERS = [
        # === PROXY (free-claude-code) ===
        AIProvider(
            name="free-claude-code",
            provider_type=ProviderType.PROXY,
            base_url="http://localhost:4000/v1/chat/completions",
            model="claude-3-5-sonnet-20241022",
            priority=1
        ),
        
        # === CLOUD PROVIDERS ===
        AIProvider(
            name="Groq",
            provider_type=ProviderType.CLOUD,
            base_url="https://api.groq.com/openai/v1/chat/completions",
            api_key_env="GROQ_API_KEY",
            model="llama-3.3-70b-versatile",
            priority=2
        ),
        AIProvider(
            name="OpenRouter",
            provider_type=ProviderType.CLOUD,
            base_url="https://openrouter.ai/api/v1/chat/completions",
            api_key_env="OPENROUTER_API_KEY",
            model="meta-llama/llama-3.3-70b-instruct:free",
            priority=3
        ),
        AIProvider(
            name="Gemini",
            provider_type=ProviderType.CLOUD,
            base_url="https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
            api_key_env="GEMINI_API_KEY",
            model="gemini-2.0-flash",
            priority=4
        ),
        AIProvider(
            name="NVIDIA NIM",
            provider_type=ProviderType.CLOUD,
            base_url="https://integrate.api.nvidia.com/v1/chat/completions",
            api_key_env="NVIDIA_API_KEY",
            model="meta/llama-3.1-8b-instruct",
            priority=5
        ),
        
        # === LOCAL PROVIDERS (Offline) ===
        AIProvider(
            name="Ollama",
            provider_type=ProviderType.LOCAL,
            base_url="http://localhost:11434/api/chat",
            model="llama3.2",
            priority=10
        ),
        AIProvider(
            name="LM Studio",
            provider_type=ProviderType.LOCAL,
            base_url="http://localhost:1234/v1/chat/completions",
            model="local-model",
            priority=11
        ),
        AIProvider(
            name="GPT4All",
            provider_type=ProviderType.LOCAL,
            base_url="http://localhost:4891/v1/chat/completions",
            model="gpt4all-model",
            priority=12
        ),
    ]
    
    def __init__(self, 
                 providers: Optional[List[AIProvider]] = None,
                 system_prompt: str = "Du bist ULTRON, ein hilfreicher deutscher KI-Assistent.",
                 timeout: int = 30,
                 verbose: bool = False):
        """
        Initialisiere UltronAI
        
        Args:
            providers: Liste von AI Providern (Standard: DEFAULT_PROVIDERS)
            system_prompt: System-Prompt fuer alle Anfragen
            timeout: Timeout in Sekunden
            verbose: Zeige Debug-Informationen
        """
        self.providers = providers or self.DEFAULT_PROVIDERS.copy()
        self.system_prompt = system_prompt
        self.timeout = timeout
        self.verbose = verbose
        self.last_provider = None
        self.conversation_history: List[Dict[str, str]] = []
        
        # Sortiere Provider nach Prioritaet
        self.providers.sort(key=lambda p: p.priority)
    
    def is_online(self) -> bool:
        """Pruefe ob Internet-Verbindung besteht"""
        try:
            socket.create_connection(("8.8.8.8", 53), timeout=3)
            return True
        except OSError:
            return False
    
    def is_provider_available(self, provider: AIProvider) -> bool:
        """Pruefe ob ein spezifischer Provider erreichbar ist"""
        try:
            if provider.provider_type == ProviderType.CLOUD:
                # Cloud Provider brauchen API Key
                if provider.api_key_env and not provider.get_api_key():
                    return False
                # Und Internet
                if not self.is_online():
                    return False
            
            # Pruefe ob der Endpoint erreichbar ist
            if provider.provider_type in [ProviderType.PROXY, ProviderType.LOCAL]:
                # Lokale Services: Teste Verbindung
                from urllib.parse import urlparse
                parsed = urlparse(provider.base_url)
                socket.create_connection((parsed.hostname, parsed.port or 80), timeout=2)
            
            return True
        except Exception:
            return False
    
    def get_available_providers(self) -> List[AIProvider]:
        """Finde alle verfuegbaren Provider"""
        online = self.is_online()
        available = []
        
        for provider in self.providers:
            if provider.provider_type == ProviderType.CLOUD and not online:
                continue
            if self.is_provider_available(provider):
                available.append(provider)
        
        return available
    
    def _call_openai_compatible(self, provider: AIProvider, messages: List[Dict]) -> Optional[str]:
        """Rufe einen OpenAI-kompatiblen Endpoint auf"""
        headers = {"Content-Type": "application/json"}
        
        api_key = provider.get_api_key()
        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"
        
        # Spezielle Header fuer bestimmte Provider
        if provider.name == "OpenRouter":
            headers["HTTP-Referer"] = "https://github.com/ultron-ai"
            headers["X-Title"] = "ULTRON AI Assistant"
        
        payload = {
            "model": provider.model,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 2048
        }
        
        try:
            response = requests.post(
                provider.base_url,
                headers=headers,
                json=payload,
                timeout=self.timeout
            )
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"]
        except Exception as e:
            if self.verbose:
                print(f"[ULTRON AI] {provider.name} Fehler: {e}")
            return None
    
    def _call_ollama(self, provider: AIProvider, messages: List[Dict]) -> Optional[str]:
        """Rufe Ollama API auf (anderes Format)"""
        # Konvertiere Messages zu Ollama Format
        ollama_messages = []
        for msg in messages:
            ollama_messages.append({
                "role": msg["role"],
                "content": msg["content"]
            })
        
        payload = {
            "model": provider.model,
            "messages": ollama_messages,
            "stream": False
        }
        
        try:
            response = requests.post(
                provider.base_url,
                json=payload,
                timeout=self.timeout
            )
            response.raise_for_status()
            data = response.json()
            return data["message"]["content"]
        except Exception as e:
            if self.verbose:
                print(f"[ULTRON AI] Ollama Fehler: {e}")
            return None
    
    def _call_provider(self, provider: AIProvider, messages: List[Dict]) -> Optional[str]:
        """Rufe einen Provider auf"""
        if provider.name == "Ollama":
            return self._call_ollama(provider, messages)
        else:
            return self._call_openai_compatible(provider, messages)
    
    def ask(self, 
            question: str, 
            context: Optional[str] = None,
            use_history: bool = True) -> str:
        """
        Stelle eine Frage an die AI
        
        Args:
            question: Die Frage/Anfrage
            context: Optionaler zusaetzlicher Kontext
            use_history: Nutze Konversationshistorie
            
        Returns:
            Antwort der AI oder Fehlermeldung
        """
        # Baue Messages auf
        messages = [{"role": "system", "content": self.system_prompt}]
        
        # Kontext hinzufuegen
        if context:
            messages.append({
                "role": "system", 
                "content": f"Zusaetzlicher Kontext: {context}"
            })
        
        # Historie hinzufuegen (letzte 10 Nachrichten)
        if use_history and self.conversation_history:
            messages.extend(self.conversation_history[-10:])
        
        # Aktuelle Frage
        messages.append({"role": "user", "content": question})
        
        # Versuche jeden Provider der Reihe nach
        for provider in self.providers:
            if not self.is_provider_available(provider):
                if self.verbose:
                    print(f"[ULTRON AI] {provider.name} nicht verfuegbar, ueberspringe...")
                continue
            
            if self.verbose:
                print(f"[ULTRON AI] Versuche {provider.name}...")
            
            response = self._call_provider(provider, messages)
            
            if response:
                self.last_provider = provider.name
                
                # Speichere in Historie
                self.conversation_history.append({"role": "user", "content": question})
                self.conversation_history.append({"role": "assistant", "content": response})
                
                # Begrenze Historie
                if len(self.conversation_history) > 20:
                    self.conversation_history = self.conversation_history[-20:]
                
                return response
        
        # Kein Provider verfuegbar
        if self.is_online():
            return "Entschuldigung, ich konnte keine AI-Verbindung herstellen. Bitte pruefe deine API-Keys."
        else:
            return "Ich bin offline und kein lokales AI-Modell (Ollama, LM Studio) ist verfuegbar."
    
    def clear_history(self):
        """Loesche Konversationshistorie"""
        self.conversation_history = []
    
    def get_status(self) -> Dict[str, Any]:
        """Hole Status aller Provider"""
        online = self.is_online()
        status = {
            "online": online,
            "last_provider": self.last_provider,
            "providers": {}
        }
        
        for provider in self.providers:
            available = self.is_provider_available(provider)
            has_key = bool(provider.get_api_key()) if provider.api_key_env else True
            status["providers"][provider.name] = {
                "type": provider.provider_type.value,
                "available": available,
                "has_api_key": has_key,
                "model": provider.model
            }
        
        return status
    
    def print_status(self):
        """Zeige formatierten Status"""
        status = self.get_status()
        
        print("\n" + "=" * 50)
        print("ULTRON AI - Provider Status")
        print("=" * 50)
        print(f"Internet: {'Verbunden' if status['online'] else 'Offline'}")
        print(f"Letzter Provider: {status['last_provider'] or 'Keiner'}")
        print("-" * 50)
        
        for name, info in status["providers"].items():
            icon = "[OK]" if info["available"] else "[--]"
            key_status = "" if info["has_api_key"] else " (API Key fehlt)"
            print(f"{icon} {name} ({info['type']}){key_status}")
            print(f"    Model: {info['model']}")
        
        print("=" * 50 + "\n")


# ===== CONVENIENCE FUNCTIONS =====

_ai_instance: Optional[UltronAI] = None

def get_ai() -> UltronAI:
    """Hole oder erstelle globale AI Instanz"""
    global _ai_instance
    if _ai_instance is None:
        _ai_instance = UltronAI()
    return _ai_instance

def ask(question: str, context: str = None) -> str:
    """Schnelle Frage an die AI"""
    return get_ai().ask(question, context)

def ai_status() -> Dict[str, Any]:
    """Hole AI Status"""
    return get_ai().get_status()

def show_ai_status():
    """Zeige AI Status"""
    get_ai().print_status()

# Deutsche Aliase
frage = ask
ki_status = ai_status
zeige_ki_status = show_ai_status


# ===== SETUP HELPER =====

def setup_free_claude_code():
    """
    Anleitung zur Installation von free-claude-code
    """
    anleitung = """
    ============================================================
    FREE-CLAUDE-CODE INSTALLATION
    ============================================================
    
    1. Klone das Repository:
       git clone https://github.com/Alishahryar1/free-claude-code.git
       cd free-claude-code
    
    2. Erstelle .env Datei:
       cp .env.example .env
    
    3. Starte den Server:
       python main.py
       
    4. Der Server laeuft auf http://localhost:4000
    
    5. ULTRON verbindet sich automatisch wenn der Server laeuft!
    
    ============================================================
    ALTERNATIVE: API KEYS DIREKT SETZEN
    ============================================================
    
    Setze diese Umgebungsvariablen fuer direkte Verbindung:
    
    - GROQ_API_KEY       (kostenlos: https://console.groq.com)
    - OPENROUTER_API_KEY (kostenlos: https://openrouter.ai)
    - GEMINI_API_KEY     (kostenlos: https://aistudio.google.com)
    
    ============================================================
    OFFLINE: OLLAMA INSTALLATION
    ============================================================
    
    1. Download: https://ollama.ai
    2. Installieren und starten
    3. Model laden: ollama pull llama3.2
    4. ULTRON nutzt Ollama automatisch wenn offline!
    
    ============================================================
    """
    print(anleitung)
    return anleitung


if __name__ == "__main__":
    # Test
    print("ULTRON AI Provider Test")
    print("-" * 40)
    
    ai = UltronAI(verbose=True)
    ai.print_status()
    
    # Test-Frage
    print("\nTest-Frage: 'Was ist 2+2?'")
    antwort = ai.ask("Was ist 2+2?")
    print(f"Antwort: {antwort}")
    print(f"Provider: {ai.last_provider}")
