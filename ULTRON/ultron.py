"""
███    ███ ██      ████████ ██████   ██████  ███    ██
██    ██ ██      ██   ██ ██████  ██    ██ ████   ██
██    ██ ██      ██   ██ ██████  ██    ██ ██ ██  ██
██    ██ ██      ██   ██ ██████  ██    ██ ██  ██ ██
████████ ██████████   ██   ██  ██████████  ██   ████
 █████  ███████████   ██   ██  █████████   ██    ███
                                                   
ULTRON AI - Advanced Desktop Voice Assistant v2.0
Mit LLM-Integration, Web Research, Kalender, Notizen & Finanzen

Author: Jonas Roelcke
"""

import datetime
import operator
import os
import subprocess
import sys
import random
import re
import webbrowser
import json
from time import sleep
import time
import threading
from pathlib import Path

# =============================================================================
# DEPENDENCY CHECK & IMPORT
# =============================================================================

# Core Dependencies
try:
    import pyttsx3
    import speech_recognition as sr
    import psutil
    import pyjokes
    import wikipedia
    import requests
    from bs4 import BeautifulSoup
except ImportError as e:
    print(f"Missing dependency: {e}")
    print("Run: pip install -r requirements.txt")
    sys.exit(1)

# Optional Dependencies
try:
    import screen_brightness_control as sbc
    BRIGHTNESS_AVAILABLE = True
except ImportError:
    BRIGHTNESS_AVAILABLE = False

try:
    import pywhatkit
    PYWHATKIT_AVAILABLE = True
except ImportError:
    PYWHATKIT_AVAILABLE = False

try:
    from pynotifier import Notification
    NOTIFICATION_AVAILABLE = True
except ImportError:
    NOTIFICATION_AVAILABLE = False

try:
    import pygame
    from pygame import mixer
    PYGAME_AVAILABLE = True
except ImportError:
    PYGAME_AVAILABLE = False

try:
    from keyboard import press, press_and_release, write
    KEYBOARD_AVAILABLE = True
except ImportError:
    KEYBOARD_AVAILABLE = False

# LLM Dependencies
try:
    import anthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False

try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

# Google Calendar
try:
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    GOOGLE_CALENDAR_AVAILABLE = True
except ImportError:
    GOOGLE_CALENDAR_AVAILABLE = False


# =============================================================================
# CONFIGURATION
# =============================================================================

class UltronConfig:
    """Konfiguration für ULTRON"""
    
    # Basis
    ASSISTANT_NAME = "ULTRON"
    RECOGNITION_LANGUAGE = "de-DE"
    SOUND_PATH = os.path.join(os.path.dirname(__file__), "sounds")
    DATA_PATH = os.path.join(os.path.dirname(__file__), "data")
    
    # Voice
    VOICE_RATE = 171
    VOICE_VOLUME = 1.0
    
    # Aktivierungswort
    WAKE_WORD = "ultron"
    USE_WAKE_WORD = False
    
    # API Keys (aus Umgebungsvariablen oder config.json)
    ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
    OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
    PERPLEXITY_API_KEY = os.environ.get("PERPLEXITY_API_KEY", "")
    ALPHA_VANTAGE_API_KEY = os.environ.get("ALPHA_VANTAGE_API_KEY", "")
    
    # LLM Settings
    DEFAULT_LLM = "claude"  # "claude", "gpt", "ollama"
    CLAUDE_MODEL = "claude-sonnet-4-20250514"
    GPT_MODEL = "gpt-4o"
    OLLAMA_MODEL = "llama3"
    OLLAMA_URL = "http://localhost:11434"
    
    # Laden aus config.json wenn vorhanden
    @classmethod
    def load_from_file(cls):
        config_path = os.path.join(os.path.dirname(__file__), "config.json")
        if os.path.exists(config_path):
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    
                # API Keys aus Config laden wenn nicht in Umgebung
                if not cls.ANTHROPIC_API_KEY and 'api_keys' in data:
                    cls.ANTHROPIC_API_KEY = data['api_keys'].get('anthropic', '')
                    cls.OPENAI_API_KEY = data['api_keys'].get('openai', '')
                    cls.PERPLEXITY_API_KEY = data['api_keys'].get('perplexity', '')
                    cls.ALPHA_VANTAGE_API_KEY = data['api_keys'].get('alpha_vantage', '')
                    
                # Andere Einstellungen
                if 'assistant' in data:
                    cls.ASSISTANT_NAME = data['assistant'].get('name', cls.ASSISTANT_NAME)
                    cls.RECOGNITION_LANGUAGE = data['assistant'].get('language', cls.RECOGNITION_LANGUAGE)
                    
            except Exception as e:
                print(f"Config load error: {e}")


# =============================================================================
# CORE ENGINE
# =============================================================================

class UltronEngine:
    """Haupt-Engine für ULTRON"""
    
    def __init__(self, config: UltronConfig = None):
        self.config = config or UltronConfig()
        self.config.load_from_file()
        self.listener = sr.Recognizer()
        self.reminders = []
        self.conversation_history = []
        
        # Daten-Ordner erstellen
        os.makedirs(self.config.DATA_PATH, exist_ok=True)
        
        # Text-to-Speech initialisieren
        self.engine = pyttsx3.init()
        voices = self.engine.getProperty('voices')
        
        # Deutsche Stimme suchen
        german_voice = None
        for voice in voices:
            if 'german' in voice.name.lower() or 'de' in voice.id.lower():
                german_voice = voice
                break
        
        if german_voice:
            self.engine.setProperty('voice', german_voice.id)
        elif len(voices) > 0:
            self.engine.setProperty('voice', voices[0].id)
            
        self.engine.setProperty('rate', self.config.VOICE_RATE)
        self.engine.setProperty('volume', self.config.VOICE_VOLUME)
        
        # Sound initialisieren
        if PYGAME_AVAILABLE:
            pygame.init()
    
    def talk(self, text: str):
        """Spricht den gegebenen Text"""
        print(f"[{self.config.ASSISTANT_NAME}]: {text}")
        self.engine.say(text)
        self.engine.runAndWait()
    
    def play_sound(self, sound_name: str):
        """Spielt einen Sound ab"""
        if PYGAME_AVAILABLE:
            sound_path = os.path.join(self.config.SOUND_PATH, f"{sound_name}.mp3")
            if os.path.exists(sound_path):
                try:
                    mixer.music.load(sound_path)
                    mixer.music.play()
                    mixer.music.set_volume(0.3)
                except Exception as e:
                    print(f"Sound error: {e}")
    
    def listen(self) -> str:
        """Hört auf Spracheingabe"""
        with sr.Microphone() as source:
            print("Listening...")
            self.listener.pause_threshold = 1
            self.listener.adjust_for_ambient_noise(source, duration=0.5)
            
            try:
                audio = self.listener.listen(source, timeout=5, phrase_time_limit=10)
            except sr.WaitTimeoutError:
                return ""
        
        try:
            print("Recognizing...")
            query = self.listener.recognize_google(audio, language=self.config.RECOGNITION_LANGUAGE)
            print(f"You said: {query}")
            return query.lower()
        except sr.UnknownValueError:
            return ""
        except sr.RequestError as e:
            print(f"API Error: {e}")
            return ""
    
    def notify(self, title: str, message: str):
        """Desktop-Benachrichtigung"""
        if NOTIFICATION_AVAILABLE:
            try:
                Notification(
                    title=title,
                    description=message,
                    duration=5,
                    urgency='normal'
                ).send()
            except:
                pass
        print(f"[Notification] {title}: {message}")


# =============================================================================
# MODULE 1: LLM INTEGRATION (Claude/GPT/Ollama)
# =============================================================================

class LLMModule:
    """LLM Integration für intelligente Gespräche"""
    
    def __init__(self, engine: UltronEngine):
        self.engine = engine
        self.config = engine.config
        self.conversation_history = []
        
        # Clients initialisieren
        self.claude_client = None
        self.openai_client = None
        
        if ANTHROPIC_AVAILABLE and self.config.ANTHROPIC_API_KEY:
            self.claude_client = anthropic.Anthropic(api_key=self.config.ANTHROPIC_API_KEY)
            
        if OPENAI_AVAILABLE and self.config.OPENAI_API_KEY:
            self.openai_client = openai.OpenAI(api_key=self.config.OPENAI_API_KEY)
    
    def chat(self, message: str, provider: str = None) -> str:
        """Sendet Nachricht an LLM und gibt Antwort zurück"""
        provider = provider or self.config.DEFAULT_LLM
        
        # Zu History hinzufügen
        self.conversation_history.append({"role": "user", "content": message})
        
        # Kontext begrenzen (letzte 20 Nachrichten)
        context = self.conversation_history[-20:]
        
        try:
            if provider == "claude" and self.claude_client:
                return self._chat_claude(message, context)
            elif provider == "gpt" and self.openai_client:
                return self._chat_gpt(message, context)
            elif provider == "ollama":
                return self._chat_ollama(message, context)
            else:
                return "Kein LLM-Provider verfügbar. Bitte API-Keys konfigurieren."
        except Exception as e:
            return f"LLM Fehler: {str(e)}"
    
    def _chat_claude(self, message: str, context: list) -> str:
        """Chat mit Claude"""
        response = self.claude_client.messages.create(
            model=self.config.CLAUDE_MODEL,
            max_tokens=1024,
            system=f"""Du bist ULTRON, ein fortschrittlicher KI-Assistent. 
Du antwortest auf Deutsch, präzise und hilfreich. 
Du bist freundlich aber professionell.
Halte Antworten kurz für Sprachausgabe (max 2-3 Sätze für einfache Fragen).""",
            messages=context
        )
        
        answer = response.content[0].text
        self.conversation_history.append({"role": "assistant", "content": answer})
        return answer
    
    def _chat_gpt(self, message: str, context: list) -> str:
        """Chat mit GPT"""
        messages = [
            {"role": "system", "content": """Du bist ULTRON, ein fortschrittlicher KI-Assistent. 
Du antwortest auf Deutsch, präzise und hilfreich.
Halte Antworten kurz für Sprachausgabe."""}
        ] + context
        
        response = self.openai_client.chat.completions.create(
            model=self.config.GPT_MODEL,
            messages=messages,
            max_tokens=1024
        )
        
        answer = response.choices[0].message.content
        self.conversation_history.append({"role": "assistant", "content": answer})
        return answer
    
    def _chat_ollama(self, message: str, context: list) -> str:
        """Chat mit lokalem Ollama"""
        try:
            response = requests.post(
                f"{self.config.OLLAMA_URL}/api/chat",
                json={
                    "model": self.config.OLLAMA_MODEL,
                    "messages": context,
                    "stream": False
                },
                timeout=60
            )
            
            if response.status_code == 200:
                answer = response.json().get('message', {}).get('content', 'Keine Antwort')
                self.conversation_history.append({"role": "assistant", "content": answer})
                return answer
            else:
                return "Ollama Fehler - ist der Server gestartet?"
        except requests.exceptions.ConnectionError:
            return "Ollama nicht erreichbar. Starte mit: ollama serve"
    
    def clear_history(self):
        """Löscht Gesprächsverlauf"""
        self.conversation_history = []
        return "Gesprächsverlauf gelöscht."
    
    def summarize(self, text: str) -> str:
        """Fasst Text zusammen"""
        return self.chat(f"Fasse folgenden Text kurz zusammen:\n\n{text}")
    
    def translate(self, text: str, target_lang: str = "english") -> str:
        """Übersetzt Text"""
        return self.chat(f"Übersetze ins {target_lang}: {text}")
    
    def code_help(self, question: str) -> str:
        """Hilft bei Code-Fragen"""
        return self.chat(f"Programmier-Frage: {question}")


# =============================================================================
# MODULE 2: WEB RESEARCH (Perplexity)
# =============================================================================

class ResearchModule:
    """Web-Recherche mit Perplexity API"""
    
    def __init__(self, engine: UltronEngine):
        self.engine = engine
        self.config = engine.config
        self.search_history = []
    
    def search(self, query: str, focus: str = "general") -> str:
        """Sucht im Internet mit Perplexity"""
        
        if not self.config.PERPLEXITY_API_KEY:
            # Fallback: Google Suche
            self.engine.talk("Perplexity API nicht konfiguriert. Öffne Google...")
            webbrowser.open(f"https://www.google.com/search?q={query}")
            return "Google-Suche geöffnet"
        
        try:
            headers = {
                "Authorization": f"Bearer {self.config.PERPLEXITY_API_KEY}",
                "Content-Type": "application/json"
            }
            
            # Focus Mapping
            focus_map = {
                "general": "internet",
                "academic": "scholar",
                "news": "news",
                "code": "github"
            }
            
            payload = {
                "model": "sonar",
                "messages": [
                    {"role": "system", "content": "Du bist ein Recherche-Assistent. Antworte präzise auf Deutsch."},
                    {"role": "user", "content": query}
                ],
                "search_domain_filter": [],
                "return_images": False,
                "search_recency_filter": "month"
            }
            
            response = requests.post(
                "https://api.perplexity.ai/chat/completions",
                headers=headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                answer = result.get('choices', [{}])[0].get('message', {}).get('content', 'Keine Ergebnisse')
                
                # In History speichern
                self.search_history.append({
                    "query": query,
                    "answer": answer,
                    "timestamp": datetime.datetime.now().isoformat()
                })
                
                return answer
            else:
                return f"Recherche-Fehler: {response.status_code}"
                
        except Exception as e:
            return f"Recherche-Fehler: {str(e)}"
    
    def search_news(self, topic: str) -> str:
        """Sucht aktuelle Nachrichten"""
        return self.search(f"Aktuelle Nachrichten zu: {topic}", focus="news")
    
    def search_academic(self, topic: str) -> str:
        """Akademische Recherche"""
        return self.search(f"Wissenschaftliche Informationen zu: {topic}", focus="academic")
    
    def fact_check(self, claim: str) -> str:
        """Faktencheck"""
        return self.search(f"Ist das wahr? Faktencheck: {claim}")
    
    def get_history(self) -> list:
        """Gibt Suchverlauf zurück"""
        return self.search_history


# =============================================================================
# MODULE 3: GOOGLE CALENDAR
# =============================================================================

class CalendarModule:
    """Google Calendar Integration"""
    
    SCOPES = ['https://www.googleapis.com/auth/calendar']
    
    def __init__(self, engine: UltronEngine):
        self.engine = engine
        self.service = None
        self.credentials_path = os.path.join(engine.config.DATA_PATH, "credentials.json")
        self.token_path = os.path.join(engine.config.DATA_PATH, "token.json")
        
        if GOOGLE_CALENDAR_AVAILABLE:
            self._init_calendar()
    
    def _init_calendar(self):
        """Initialisiert Google Calendar API"""
        creds = None
        
        if os.path.exists(self.token_path):
            creds = Credentials.from_authorized_user_file(self.token_path, self.SCOPES)
        
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            elif os.path.exists(self.credentials_path):
                flow = InstalledAppFlow.from_client_secrets_file(self.credentials_path, self.SCOPES)
                creds = flow.run_local_server(port=0)
                
                with open(self.token_path, 'w') as token:
                    token.write(creds.to_json())
        
        if creds:
            self.service = build('calendar', 'v3', credentials=creds)
    
    def get_events_today(self) -> str:
        """Holt Termine für heute"""
        if not self.service:
            return "Google Calendar nicht konfiguriert."
        
        try:
            today = datetime.datetime.now().date()
            start = datetime.datetime.combine(today, datetime.time.min).isoformat() + 'Z'
            end = datetime.datetime.combine(today, datetime.time.max).isoformat() + 'Z'
            
            events_result = self.service.events().list(
                calendarId='primary',
                timeMin=start,
                timeMax=end,
                maxResults=10,
                singleEvents=True,
                orderBy='startTime'
            ).execute()
            
            events = events_result.get('items', [])
            
            if not events:
                return "Keine Termine heute."
            
            result = "Deine Termine heute:\n"
            for event in events:
                start_time = event['start'].get('dateTime', event['start'].get('date'))
                if 'T' in start_time:
                    time_str = datetime.datetime.fromisoformat(start_time.replace('Z', '+00:00')).strftime('%H:%M')
                else:
                    time_str = "Ganztägig"
                result += f"• {time_str}: {event['summary']}\n"
            
            return result
            
        except Exception as e:
            return f"Kalender-Fehler: {str(e)}"
    
    def get_events_week(self) -> str:
        """Holt Termine für diese Woche"""
        if not self.service:
            return "Google Calendar nicht konfiguriert."
        
        try:
            today = datetime.datetime.now()
            week_end = today + datetime.timedelta(days=7)
            
            events_result = self.service.events().list(
                calendarId='primary',
                timeMin=today.isoformat() + 'Z',
                timeMax=week_end.isoformat() + 'Z',
                maxResults=20,
                singleEvents=True,
                orderBy='startTime'
            ).execute()
            
            events = events_result.get('items', [])
            
            if not events:
                return "Keine Termine diese Woche."
            
            result = "Deine Termine diese Woche:\n"
            for event in events:
                start_time = event['start'].get('dateTime', event['start'].get('date'))
                dt = datetime.datetime.fromisoformat(start_time.replace('Z', '+00:00'))
                weekdays = ['Mo', 'Di', 'Mi', 'Do', 'Fr', 'Sa', 'So']
                day_str = weekdays[dt.weekday()]
                time_str = dt.strftime('%H:%M') if 'T' in start_time else "Ganztägig"
                result += f"• {day_str} {time_str}: {event['summary']}\n"
            
            return result
            
        except Exception as e:
            return f"Kalender-Fehler: {str(e)}"
    
    def add_event(self, title: str, start_time: datetime.datetime, 
                  duration_minutes: int = 60, description: str = "") -> str:
        """Fügt einen Termin hinzu"""
        if not self.service:
            return "Google Calendar nicht konfiguriert."
        
        try:
            end_time = start_time + datetime.timedelta(minutes=duration_minutes)
            
            event = {
                'summary': title,
                'description': description,
                'start': {
                    'dateTime': start_time.isoformat(),
                    'timeZone': 'Europe/Berlin',
                },
                'end': {
                    'dateTime': end_time.isoformat(),
                    'timeZone': 'Europe/Berlin',
                },
            }
            
            event = self.service.events().insert(calendarId='primary', body=event).execute()
            return f"Termin '{title}' erstellt für {start_time.strftime('%d.%m.%Y %H:%M')}"
            
        except Exception as e:
            return f"Fehler beim Erstellen: {str(e)}"
    
    def delete_event(self, event_id: str) -> str:
        """Löscht einen Termin"""
        if not self.service:
            return "Google Calendar nicht konfiguriert."
        
        try:
            self.service.events().delete(calendarId='primary', eventId=event_id).execute()
            return "Termin gelöscht."
        except Exception as e:
            return f"Fehler beim Löschen: {str(e)}"


# =============================================================================
# MODULE 4: NOTES SYSTEM
# =============================================================================

class NotesModule:
    """Lokales Notizen-System mit Suche"""
    
    def __init__(self, engine: UltronEngine):
        self.engine = engine
        self.notes_path = os.path.join(engine.config.DATA_PATH, "notes")
        os.makedirs(self.notes_path, exist_ok=True)
        self.index_path = os.path.join(self.notes_path, "index.json")
        self._load_index()
    
    def _load_index(self):
        """Lädt Notizen-Index"""
        if os.path.exists(self.index_path):
            with open(self.index_path, 'r', encoding='utf-8') as f:
                self.index = json.load(f)
        else:
            self.index = {"notes": [], "tags": {}}
    
    def _save_index(self):
        """Speichert Notizen-Index"""
        with open(self.index_path, 'w', encoding='utf-8') as f:
            json.dump(self.index, f, ensure_ascii=False, indent=2)
    
    def create_note(self, title: str, content: str, tags: list = None) -> str:
        """Erstellt eine neue Notiz"""
        note_id = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{note_id}.md"
        filepath = os.path.join(self.notes_path, filename)
        
        # Notiz schreiben
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(f"# {title}\n\n")
            f.write(f"*Erstellt: {datetime.datetime.now().strftime('%d.%m.%Y %H:%M')}*\n\n")
            if tags:
                f.write(f"Tags: {', '.join(tags)}\n\n")
            f.write("---\n\n")
            f.write(content)
        
        # Index aktualisieren
        note_entry = {
            "id": note_id,
            "title": title,
            "filename": filename,
            "tags": tags or [],
            "created": datetime.datetime.now().isoformat(),
            "updated": datetime.datetime.now().isoformat()
        }
        self.index["notes"].append(note_entry)
        
        # Tags indexieren
        for tag in (tags or []):
            if tag not in self.index["tags"]:
                self.index["tags"][tag] = []
            self.index["tags"][tag].append(note_id)
        
        self._save_index()
        return f"Notiz '{title}' erstellt."
    
    def get_note(self, note_id: str) -> str:
        """Liest eine Notiz"""
        for note in self.index["notes"]:
            if note["id"] == note_id or note["title"].lower() == note_id.lower():
                filepath = os.path.join(self.notes_path, note["filename"])
                if os.path.exists(filepath):
                    with open(filepath, 'r', encoding='utf-8') as f:
                        return f.read()
        return "Notiz nicht gefunden."
    
    def list_notes(self, limit: int = 10) -> str:
        """Listet alle Notizen"""
        if not self.index["notes"]:
            return "Keine Notizen vorhanden."
        
        result = "Deine Notizen:\n"
        for note in sorted(self.index["notes"], key=lambda x: x["created"], reverse=True)[:limit]:
            tags = ", ".join(note["tags"]) if note["tags"] else "keine Tags"
            result += f"• {note['title']} ({tags})\n"
        
        return result
    
    def search_notes(self, query: str) -> str:
        """Durchsucht Notizen"""
        results = []
        query_lower = query.lower()
        
        for note in self.index["notes"]:
            # Suche in Titel
            if query_lower in note["title"].lower():
                results.append(note)
                continue
            
            # Suche in Tags
            if any(query_lower in tag.lower() for tag in note["tags"]):
                results.append(note)
                continue
            
            # Suche in Inhalt
            filepath = os.path.join(self.notes_path, note["filename"])
            if os.path.exists(filepath):
                with open(filepath, 'r', encoding='utf-8') as f:
                    if query_lower in f.read().lower():
                        results.append(note)
        
        if not results:
            return f"Keine Notizen zu '{query}' gefunden."
        
        result = f"Gefunden ({len(results)}):\n"
        for note in results[:5]:
            result += f"• {note['title']}\n"
        
        return result
    
    def delete_note(self, note_id: str) -> str:
        """Löscht eine Notiz"""
        for i, note in enumerate(self.index["notes"]):
            if note["id"] == note_id or note["title"].lower() == note_id.lower():
                filepath = os.path.join(self.notes_path, note["filename"])
                if os.path.exists(filepath):
                    os.remove(filepath)
                
                # Aus Index entfernen
                del self.index["notes"][i]
                
                # Tags aufräumen
                for tag in note["tags"]:
                    if tag in self.index["tags"] and note_id in self.index["tags"][tag]:
                        self.index["tags"][tag].remove(note_id)
                
                self._save_index()
                return f"Notiz '{note['title']}' gelöscht."
        
        return "Notiz nicht gefunden."
    
    def quick_note(self, content: str) -> str:
        """Schnelle Notiz ohne Titel"""
        title = f"Schnellnotiz {datetime.datetime.now().strftime('%d.%m %H:%M')}"
        return self.create_note(title, content, ["schnellnotiz"])


# =============================================================================
# MODULE 5: FINANCE & PORTFOLIO
# =============================================================================

class FinanceModule:
    """Finanzen & Portfolio Tracking"""
    
    def __init__(self, engine: UltronEngine):
        self.engine = engine
        self.config = engine.config
        self.portfolio_path = os.path.join(engine.config.DATA_PATH, "portfolio.json")
        self._load_portfolio()
    
    def _load_portfolio(self):
        """Lädt Portfolio"""
        if os.path.exists(self.portfolio_path):
            with open(self.portfolio_path, 'r', encoding='utf-8') as f:
                self.portfolio = json.load(f)
        else:
            self.portfolio = {
                "holdings": [],
                "watchlist": [],
                "transactions": []
            }
    
    def _save_portfolio(self):
        """Speichert Portfolio"""
        with open(self.portfolio_path, 'w', encoding='utf-8') as f:
            json.dump(self.portfolio, f, ensure_ascii=False, indent=2)
    
    def get_stock_price(self, symbol: str) -> dict:
        """Holt aktuellen Aktienkurs"""
        # Versuche Alpha Vantage
        if self.config.ALPHA_VANTAGE_API_KEY:
            try:
                url = f"https://www.alphavantage.co/query"
                params = {
                    "function": "GLOBAL_QUOTE",
                    "symbol": symbol,
                    "apikey": self.config.ALPHA_VANTAGE_API_KEY
                }
                response = requests.get(url, params=params, timeout=10)
                data = response.json()
                
                if "Global Quote" in data:
                    quote = data["Global Quote"]
                    return {
                        "symbol": symbol,
                        "price": float(quote.get("05. price", 0)),
                        "change": float(quote.get("09. change", 0)),
                        "change_percent": quote.get("10. change percent", "0%"),
                        "volume": int(quote.get("06. volume", 0))
                    }
            except Exception as e:
                print(f"Alpha Vantage Error: {e}")
        
        # Fallback: Yahoo Finance Scraping
        try:
            url = f"https://finance.yahoo.com/quote/{symbol}"
            headers = {"User-Agent": "Mozilla/5.0"}
            response = requests.get(url, headers=headers, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Preis finden
            price_elem = soup.find('fin-streamer', {'data-field': 'regularMarketPrice'})
            if price_elem:
                return {
                    "symbol": symbol,
                    "price": float(price_elem.get('value', 0)),
                    "source": "yahoo"
                }
        except Exception as e:
            print(f"Yahoo Finance Error: {e}")
        
        return {"symbol": symbol, "error": "Kurs nicht gefunden"}
    
    def add_to_portfolio(self, symbol: str, shares: float, buy_price: float) -> str:
        """Fügt Position zum Portfolio hinzu"""
        position = {
            "symbol": symbol.upper(),
            "shares": shares,
            "buy_price": buy_price,
            "buy_date": datetime.datetime.now().isoformat()
        }
        
        self.portfolio["holdings"].append(position)
        
        # Transaktion loggen
        self.portfolio["transactions"].append({
            "type": "buy",
            "symbol": symbol.upper(),
            "shares": shares,
            "price": buy_price,
            "date": datetime.datetime.now().isoformat()
        })
        
        self._save_portfolio()
        return f"{shares} {symbol.upper()} zu {buy_price}€ hinzugefügt."
    
    def get_portfolio_summary(self) -> str:
        """Portfolio-Übersicht"""
        if not self.portfolio["holdings"]:
            return "Dein Portfolio ist leer."
        
        total_value = 0
        total_cost = 0
        result = "📊 Dein Portfolio:\n\n"
        
        for holding in self.portfolio["holdings"]:
            symbol = holding["symbol"]
            shares = holding["shares"]
            buy_price = holding["buy_price"]
            
            # Aktuellen Kurs holen
            current = self.get_stock_price(symbol)
            current_price = current.get("price", buy_price)
            
            value = shares * current_price
            cost = shares * buy_price
            profit = value - cost
            profit_pct = ((value / cost) - 1) * 100 if cost > 0 else 0
            
            emoji = "🟢" if profit >= 0 else "🔴"
            
            result += f"{emoji} {symbol}: {shares} @ {current_price:.2f}€\n"
            result += f"   Wert: {value:.2f}€ ({profit_pct:+.1f}%)\n"
            
            total_value += value
            total_cost += cost
        
        total_profit = total_value - total_cost
        total_pct = ((total_value / total_cost) - 1) * 100 if total_cost > 0 else 0
        
        result += f"\n━━━━━━━━━━━━━━━━━━\n"
        result += f"💰 Gesamtwert: {total_value:.2f}€\n"
        result += f"📈 Gewinn/Verlust: {total_profit:+.2f}€ ({total_pct:+.1f}%)"
        
        return result
    
    def add_to_watchlist(self, symbol: str) -> str:
        """Fügt Symbol zur Watchlist hinzu"""
        symbol = symbol.upper()
        if symbol not in self.portfolio["watchlist"]:
            self.portfolio["watchlist"].append(symbol)
            self._save_portfolio()
            return f"{symbol} zur Watchlist hinzugefügt."
        return f"{symbol} ist bereits auf der Watchlist."
    
    def get_watchlist(self) -> str:
        """Zeigt Watchlist mit Kursen"""
        if not self.portfolio["watchlist"]:
            return "Deine Watchlist ist leer."
        
        result = "👀 Deine Watchlist:\n\n"
        
        for symbol in self.portfolio["watchlist"]:
            quote = self.get_stock_price(symbol)
            if "error" not in quote:
                change = quote.get("change_percent", "N/A")
                emoji = "🟢" if float(quote.get("change", 0)) >= 0 else "🔴"
                result += f"{emoji} {symbol}: {quote['price']:.2f}€ ({change})\n"
            else:
                result += f"⚪ {symbol}: Kurs nicht verfügbar\n"
        
        return result
    
    def get_market_summary(self) -> str:
        """Markt-Übersicht (DAX, S&P 500, etc.)"""
        indices = ["^GDAXI", "^GSPC", "^DJI", "^IXIC"]  # DAX, S&P500, Dow, Nasdaq
        names = {"^GDAXI": "DAX", "^GSPC": "S&P 500", "^DJI": "Dow Jones", "^IXIC": "NASDAQ"}
        
        result = "📈 Markt-Übersicht:\n\n"
        
        for idx in indices:
            quote = self.get_stock_price(idx)
            name = names.get(idx, idx)
            if "error" not in quote:
                change = quote.get("change_percent", "N/A")
                emoji = "🟢" if float(quote.get("change", 0)) >= 0 else "🔴"
                result += f"{emoji} {name}: {quote['price']:,.0f} ({change})\n"
        
        return result


# =============================================================================
# BASIC FEATURES (from v1)
# =============================================================================

class UltronFeatures:
    """Basis-Features für ULTRON"""
    
    def __init__(self, engine: UltronEngine):
        self.engine = engine
    
    def get_time(self):
        """Aktuelle Uhrzeit"""
        current_time = datetime.datetime.now().strftime('%H:%M')
        self.engine.talk(f"Es ist {current_time} Uhr")
    
    def get_date(self):
        """Aktuelles Datum"""
        today = datetime.datetime.now()
        date_str = today.strftime('%d. %B %Y')
        weekdays = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]
        weekday = weekdays[today.weekday()]
        self.engine.talk(f"Heute ist {weekday}, der {date_str}")
    
    def get_battery(self):
        """Batteriestatus"""
        battery = psutil.sensors_battery()
        if battery:
            percent = battery.percent
            plugged = "und lädt" if battery.power_plugged else "auf Batterie"
            self.engine.talk(f"Der Akku ist bei {percent} Prozent {plugged}")
        else:
            self.engine.talk("Konnte Batteriestatus nicht ermitteln")
    
    def set_brightness(self, level: int):
        """Bildschirmhelligkeit"""
        if BRIGHTNESS_AVAILABLE:
            try:
                sbc.set_brightness(level)
                self.engine.talk(f"Helligkeit auf {level} Prozent gesetzt")
            except:
                self.engine.talk("Konnte Helligkeit nicht ändern")
        else:
            self.engine.talk("Helligkeitssteuerung nicht verfügbar")
    
    def search_google(self, query: str):
        """Google-Suche"""
        self.engine.talk(f"Suche nach {query}")
        webbrowser.open(f"https://www.google.com/search?q={query}")
    
    def search_wikipedia(self, query: str):
        """Wikipedia-Suche"""
        try:
            wikipedia.set_lang("de")
            result = wikipedia.summary(query, sentences=2)
            self.engine.talk(result)
        except:
            self.engine.talk("Konnte nichts dazu finden")
    
    def play_youtube(self, query: str):
        """YouTube abspielen"""
        if PYWHATKIT_AVAILABLE:
            self.engine.talk(f"Spiele {query} auf YouTube")
            pywhatkit.playonyt(query)
        else:
            webbrowser.open(f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}")
            self.engine.talk(f"Öffne YouTube Suche für {query}")
    
    def tell_joke(self):
        """Witz erzählen"""
        try:
            joke = pyjokes.get_joke(language='de')
        except:
            joke = pyjokes.get_joke(language='en')
        self.engine.talk(joke)
    
    def calculate(self, expression: str):
        """Rechner"""
        try:
            expression = expression.replace("plus", "+").replace("minus", "-")
            expression = expression.replace("mal", "*").replace("geteilt durch", "/")
            
            allowed_chars = set("0123456789+-*/.() ")
            if all(c in allowed_chars for c in expression):
                result = eval(expression)
                self.engine.talk(f"Das Ergebnis ist {result}")
            else:
                self.engine.talk("Ungültiger Ausdruck")
        except Exception as e:
            self.engine.talk(f"Konnte nicht berechnen: {e}")
    
    def open_app(self, app_name: str):
        """App öffnen"""
        apps = {
            "chrome": "chrome", "firefox": "firefox", "notepad": "notepad",
            "calculator": "calc", "explorer": "explorer", "terminal": "cmd",
            "word": "winword", "excel": "excel", "powerpoint": "powerpnt"
        }
        
        app_lower = app_name.lower()
        if app_lower in apps:
            try:
                subprocess.Popen(apps[app_lower])
                self.engine.talk(f"Öffne {app_name}")
            except:
                self.engine.talk(f"Konnte {app_name} nicht öffnen")
        else:
            try:
                subprocess.Popen(app_name)
                self.engine.talk(f"Öffne {app_name}")
            except:
                self.engine.talk(f"Anwendung {app_name} nicht gefunden")


# =============================================================================
# MAIN ULTRON CLASS
# =============================================================================

class ULTRON:
    """Haupt-ULTRON Klasse v2.0"""
    
    def __init__(self, config: UltronConfig = None):
        self.config = config or UltronConfig()
        self.engine = UltronEngine(self.config)
        
        # Module initialisieren
        self.features = UltronFeatures(self.engine)
        self.llm = LLMModule(self.engine)
        self.research = ResearchModule(self.engine)
        self.calendar = CalendarModule(self.engine)
        self.notes = NotesModule(self.engine)
        self.finance = FinanceModule(self.engine)
        
        self.running = False
    
    def greet(self):
        """Begrüßung"""
        hour = datetime.datetime.now().hour
        
        if 5 <= hour < 12:
            greeting = "Guten Morgen"
        elif 12 <= hour < 18:
            greeting = "Guten Tag"
        elif 18 <= hour < 22:
            greeting = "Guten Abend"
        else:
            greeting = "Gute Nacht"
        
        self.engine.play_sound("intro")
        self.engine.talk(f"{greeting}! Ich bin {self.config.ASSISTANT_NAME} Version 2. "
                        "Ich habe jetzt KI-Gespräche, Web-Recherche, Kalender, Notizen und Finanzen!")
    
    def process_command(self, command: str) -> bool:
        """Verarbeitet Sprachbefehle"""
        
        if not command:
            return True
        
        # === BEENDEN ===
        if any(word in command for word in ['beenden', 'tschüss', 'exit', 'quit']):
            self.engine.talk("Auf Wiedersehen!")
            return False
        
        # === LLM BEFEHLE ===
        elif any(word in command for word in ['frag', 'erkläre', 'was ist', 'wer ist', 'warum', 'wie funktioniert']):
            self.engine.talk("Denke nach...")
            response = self.llm.chat(command)
            self.engine.talk(response[:500])  # Limit für Sprachausgabe
        
        elif 'übersetze' in command:
            text = command.replace('übersetze', '').strip()
            response = self.llm.translate(text)
            self.engine.talk(response)
        
        elif 'code hilfe' in command or 'programmier' in command:
            question = command.replace('code hilfe', '').replace('programmier', '').strip()
            response = self.llm.code_help(question)
            self.engine.talk(response[:500])
        
        # === RESEARCH BEFEHLE ===
        elif 'recherchiere' in command or 'recherche' in command:
            query = command.replace('recherchiere', '').replace('recherche', '').strip()
            self.engine.talk("Recherchiere...")
            response = self.research.search(query)
            self.engine.talk(response[:500])
        
        elif 'nachrichten zu' in command or 'news zu' in command:
            topic = command.replace('nachrichten zu', '').replace('news zu', '').strip()
            self.engine.talk("Suche Nachrichten...")
            response = self.research.search_news(topic)
            self.engine.talk(response[:500])
        
        elif 'faktencheck' in command:
            claim = command.replace('faktencheck', '').strip()
            response = self.research.fact_check(claim)
            self.engine.talk(response[:500])
        
        # === KALENDER BEFEHLE ===
        elif 'termine heute' in command or 'kalender heute' in command:
            response = self.calendar.get_events_today()
            self.engine.talk(response)
        
        elif 'termine woche' in command or 'kalender woche' in command:
            response = self.calendar.get_events_week()
            self.engine.talk(response)
        
        # === NOTIZEN BEFEHLE ===
        elif 'neue notiz' in command or 'notiz erstellen' in command:
            self.engine.talk("Was ist der Titel?")
            title = self.engine.listen()
            self.engine.talk("Was soll ich notieren?")
            content = self.engine.listen()
            response = self.notes.create_note(title, content)
            self.engine.talk(response)
        
        elif 'schnellnotiz' in command or 'merke dir' in command:
            content = command.replace('schnellnotiz', '').replace('merke dir', '').strip()
            if content:
                response = self.notes.quick_note(content)
                self.engine.talk(response)
        
        elif 'meine notizen' in command or 'liste notizen' in command:
            response = self.notes.list_notes()
            self.engine.talk(response)
        
        elif 'suche notiz' in command:
            query = command.replace('suche notiz', '').strip()
            response = self.notes.search_notes(query)
            self.engine.talk(response)
        
        # === FINANZEN BEFEHLE ===
        elif 'aktienkurs' in command or 'kurs von' in command:
            symbol = command.replace('aktienkurs', '').replace('kurs von', '').strip()
            quote = self.finance.get_stock_price(symbol)
            if "error" not in quote:
                self.engine.talk(f"{symbol} steht bei {quote['price']:.2f} Euro")
            else:
                self.engine.talk(f"Konnte Kurs für {symbol} nicht finden")
        
        elif 'mein portfolio' in command or 'portfolio übersicht' in command:
            response = self.finance.get_portfolio_summary()
            self.engine.talk(response)
        
        elif 'watchlist' in command:
            response = self.finance.get_watchlist()
            self.engine.talk(response)
        
        elif 'marktübersicht' in command or 'märkte' in command:
            response = self.finance.get_market_summary()
            self.engine.talk(response)
        
        # === STANDARD BEFEHLE ===
        elif any(word in command for word in ['uhrzeit', 'wie spät', 'zeit']):
            self.features.get_time()
        
        elif any(word in command for word in ['datum', 'welcher tag']):
            self.features.get_date()
        
        elif any(word in command for word in ['akku', 'batterie']):
            self.features.get_battery()
        
        elif 'helligkeit' in command:
            numbers = re.findall(r'\d+', command)
            if numbers:
                self.features.set_brightness(int(numbers[0]))
        
        elif command.startswith('suche') or command.startswith('google'):
            query = command.replace('suche', '').replace('google', '').strip()
            self.features.search_google(query)
        
        elif any(word in command for word in ['spiel', 'youtube']):
            query = command.replace('spiel', '').replace('youtube', '').strip()
            self.features.play_youtube(query)
        
        elif command.startswith('öffne'):
            target = command.replace('öffne', '').strip()
            self.features.open_app(target)
        
        elif 'witz' in command:
            self.features.tell_joke()
        
        elif any(word in command for word in ['rechne', 'berechne']):
            expression = command.replace('rechne', '').replace('berechne', '').strip()
            self.features.calculate(expression)
        
        elif any(word in command for word in ['hilfe', 'was kannst du']):
            self.engine.talk("Ich kann jetzt viel mehr! Frag mich etwas mit 'erkläre' für KI-Antworten, "
                           "'recherchiere' für Websuche, 'termine heute' für Kalender, "
                           "'neue notiz' für Notizen, oder 'mein portfolio' für Finanzen.")
        
        # === FALLBACK: LLM ===
        else:
            # Bei unbekannten Befehlen an LLM weiterleiten
            if self.llm.claude_client or self.llm.openai_client:
                self.engine.talk("Lass mich nachdenken...")
                response = self.llm.chat(command)
                self.engine.talk(response[:500])
            else:
                self.engine.talk("Das habe ich nicht verstanden. Sage 'Hilfe' für eine Übersicht.")
        
        return True
    
    def run(self):
        """Startet ULTRON"""
        self.running = True
        self.greet()
        
        print("\n" + "="*60)
        print(f"🤖 {self.config.ASSISTANT_NAME} v2.0 ist aktiv!")
        print("="*60)
        print("\n📋 Neue Befehle:")
        print("   • 'frag/erkläre...' → KI-Gespräch")
        print("   • 'recherchiere...' → Web-Recherche")
        print("   • 'termine heute' → Kalender")
        print("   • 'neue notiz' → Notizen")
        print("   • 'mein portfolio' → Finanzen")
        print("   • 'beenden' → Schließen")
        print("="*60 + "\n")
        
        while self.running:
            command = self.engine.listen()
            
            if self.config.USE_WAKE_WORD and self.config.WAKE_WORD not in command:
                continue
            
            command = command.replace(self.config.WAKE_WORD, '').strip()
            
            if not self.process_command(command):
                self.running = False


# =============================================================================
# ENTRY POINT
# =============================================================================

if __name__ == "__main__":
    print("""
    ██    ██ ██   ████████ ██████   ██████  ███    ██
    ██    ██ ██      ██    ██   ██ ██    ██ ████   ██
    ██    ██ ██      ██    ██████  ██    ██ ██ ██  ██
    ██    ██ ██      ██    ██   ██ ██    ██ ██  ██ ██
     ██████  ███████ ██    ██   ██  ██████  ██   ████
    
    ⚡ ULTRON AI Assistant v2.0
    🧠 Mit KI-Integration, Web-Recherche & mehr!
    
    Starting...
    """)
    
    ultron = ULTRON()
    
    try:
        ultron.run()
    except KeyboardInterrupt:
        print("\n\n👋 ULTRON beendet.")
    except Exception as e:
        print(f"\n❌ Fehler: {e}")
        raise
