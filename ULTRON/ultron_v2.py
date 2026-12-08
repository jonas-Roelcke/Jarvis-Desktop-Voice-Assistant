"""
██╗   ██╗██╗  ████████╗██████╗  ██████╗ ███╗   ██╗
██║   ██║██║  ╚══██╔══╝██╔══██╗██╔═══██╗████╗  ██║
██║   ██║██║     ██║   ██████╔╝██║   ██║██╔██╗ ██║
██║   ██║██║     ██║   ██╔══██╗██║   ██║██║╚██╗██║
╚██████╔╝███████╗██║   ██║  ██║╚██████╔╝██║ ╚████║
 ╚═════╝ ╚══════╝╚═╝   ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═══╝
                                                   
ULTRON AI v2.0 - Advanced Desktop Voice Assistant
With LLM Integration, Web Research, Calendar, Notes & Finance

Author: Jonas Roelcke / Atticus AI
"""

import datetime
import os
import subprocess
import sys
import random
import re
import webbrowser
import json
from time import sleep
import time

# =============================================================================
# DEPENDENCY CHECK
# =============================================================================

def check_dependencies():
    """Prüft und installiert fehlende Dependencies"""
    required = [
        'pyttsx3', 'SpeechRecognition', 'psutil', 'pyjokes', 
        'wikipedia', 'requests', 'beautifulsoup4'
    ]
    
    missing = []
    for package in required:
        try:
            __import__(package.replace('-', '_').split('4')[0])
        except ImportError:
            missing.append(package)
    
    if missing:
        print(f"Installing missing packages: {', '.join(missing)}")
        for package in missing:
            os.system(f"{sys.executable} -m pip install {package}")

check_dependencies()

# Core Dependencies
import pyttsx3
import speech_recognition as sr
import psutil
import pyjokes
import wikipedia
import requests
from bs4 import BeautifulSoup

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
    from keyboard import press, press_and_release, write
    KEYBOARD_AVAILABLE = True
except ImportError:
    KEYBOARD_AVAILABLE = False

# ULTRON Modules (new advanced features)
try:
    from modules.llm_integration import get_llm_manager, ask_ai
    LLM_AVAILABLE = True
except ImportError:
    LLM_AVAILABLE = False
    print("[WARNING] LLM module not available")

try:
    from modules.web_research import get_research_manager, quick_research, get_latest_news
    RESEARCH_AVAILABLE = True
except ImportError:
    RESEARCH_AVAILABLE = False
    print("[WARNING] Web research module not available")

try:
    from modules.calendar_integration import get_calendar_manager, add_event, get_today_agenda, get_next_appointment
    CALENDAR_AVAILABLE = True
except ImportError:
    CALENDAR_AVAILABLE = False
    print("[WARNING] Calendar module not available")

try:
    from modules.notes_system import get_notes_manager, quick_note, search_notes, get_recent_notes
    NOTES_AVAILABLE = True
except ImportError:
    NOTES_AVAILABLE = False
    print("[WARNING] Notes module not available")

try:
    from modules.finance_tracker import get_finance_manager, get_stock, get_crypto, get_portfolio
    FINANCE_AVAILABLE = True
except ImportError:
    FINANCE_AVAILABLE = False
    print("[WARNING] Finance module not available")


# =============================================================================
# CONFIGURATION
# =============================================================================

class UltronConfig:
    """ULTRON Konfiguration"""
    
    ASSISTANT_NAME = "ULTRON"
    RECOGNITION_LANGUAGE = "de-DE"
    VOICE_RATE = 171
    VOICE_VOLUME = 1.0
    WAKE_WORD = "ultron"
    USE_WAKE_WORD = False
    
    # Verzeichnisse
    BASE_DIR = os.path.expanduser("~/.ultron")
    SOUND_PATH = os.path.join(os.path.dirname(__file__), "sounds")
    
    @classmethod
    def ensure_dirs(cls):
        """Erstellt notwendige Verzeichnisse"""
        os.makedirs(cls.BASE_DIR, exist_ok=True)


# =============================================================================
# CORE ENGINE
# =============================================================================

class UltronEngine:
    """Haupt-Engine für ULTRON"""
    
    def __init__(self, config: UltronConfig = None):
        self.config = config or UltronConfig()
        self.config.ensure_dirs()
        
        self.listener = sr.Recognizer()
        
        # Text-to-Speech
        self.engine = pyttsx3.init()
        voices = self.engine.getProperty('voices')
        
        # Deutsche Stimme finden
        for voice in voices:
            if 'german' in voice.name.lower() or 'de' in voice.id.lower():
                self.engine.setProperty('voice', voice.id)
                break
        
        self.engine.setProperty('rate', self.config.VOICE_RATE)
        self.engine.setProperty('volume', self.config.VOICE_VOLUME)
    
    def talk(self, text: str):
        """Spricht Text"""
        print(f"🔴 [{self.config.ASSISTANT_NAME}]: {text}")
        self.engine.say(text)
        self.engine.runAndWait()
    
    def listen(self) -> str:
        """Hört auf Spracheingabe"""
        with sr.Microphone() as source:
            print("🎤 Listening...")
            self.listener.pause_threshold = 1
            self.listener.adjust_for_ambient_noise(source, duration=0.5)
            
            try:
                audio = self.listener.listen(source, timeout=5, phrase_time_limit=15)
            except sr.WaitTimeoutError:
                return ""
        
        try:
            print("🔄 Recognizing...")
            query = self.listener.recognize_google(audio, language=self.config.RECOGNITION_LANGUAGE)
            print(f"👤 You: {query}")
            return query.lower()
        except sr.UnknownValueError:
            return ""
        except sr.RequestError as e:
            print(f"❌ API Error: {e}")
            return ""


# =============================================================================
# ADVANCED FEATURES
# =============================================================================

class AdvancedFeatures:
    """Erweiterte Features mit LLM, Research, etc."""
    
    def __init__(self, engine: UltronEngine):
        self.engine = engine
    
    # === LLM / AI Chat ===
    
    def ask_ai_question(self, question: str):
        """Stellt eine Frage an die KI"""
        if not LLM_AVAILABLE:
            self.engine.talk("KI-Modul nicht verfügbar. Bitte API Keys konfigurieren.")
            return
        
        self.engine.talk("Lass mich nachdenken...")
        
        try:
            response = ask_ai(question)
            # Kürze lange Antworten für Sprachausgabe
            if len(response) > 500:
                spoken = response[:500] + "... Ich habe die vollständige Antwort in der Konsole ausgegeben."
                print(f"\n📝 Vollständige Antwort:\n{response}\n")
            else:
                spoken = response
            
            self.engine.talk(spoken)
        except Exception as e:
            self.engine.talk(f"Fehler bei der KI-Anfrage: {e}")
    
    def change_ai_provider(self, provider: str):
        """Wechselt den KI-Provider"""
        if not LLM_AVAILABLE:
            self.engine.talk("KI-Modul nicht verfügbar.")
            return
        
        manager = get_llm_manager()
        available = manager.get_available_providers()
        
        if provider in available:
            manager.set_provider(provider)
            self.engine.talk(f"KI-Provider zu {provider} gewechselt.")
        else:
            self.engine.talk(f"Provider {provider} nicht verfügbar. Verfügbar sind: {', '.join(available)}")
    
    # === Web Research ===
    
    def web_research(self, query: str):
        """Führt eine Web-Recherche durch"""
        if not RESEARCH_AVAILABLE:
            # Fallback: Google Suche öffnen
            self.engine.talk(f"Öffne Google Suche für {query}")
            webbrowser.open(f"https://www.google.com/search?q={query}")
            return
        
        self.engine.talk(f"Recherchiere zu {query}...")
        
        try:
            result = quick_research(query)
            # Kürze für Sprachausgabe
            if len(result) > 400:
                spoken = result[:400] + "..."
                print(f"\n📚 Vollständiges Ergebnis:\n{result}\n")
            else:
                spoken = result
            
            self.engine.talk(spoken)
        except Exception as e:
            self.engine.talk(f"Recherche-Fehler: {e}")
    
    def get_news(self, category: str = "general"):
        """Holt aktuelle Nachrichten"""
        if not RESEARCH_AVAILABLE:
            self.engine.talk("Öffne Tagesschau...")
            webbrowser.open("https://www.tagesschau.de")
            return
        
        self.engine.talk("Hole aktuelle Nachrichten...")
        
        try:
            news = get_latest_news(category)
            if news:
                self.engine.talk(f"Hier sind die Top {len(news)} Nachrichten:")
                for i, item in enumerate(news[:5], 1):
                    self.engine.talk(f"{i}. {item.title}")
                    time.sleep(0.3)
            else:
                self.engine.talk("Konnte keine Nachrichten laden.")
        except Exception as e:
            self.engine.talk(f"News-Fehler: {e}")
    
    # === Calendar ===
    
    def get_todays_events(self):
        """Holt heutige Termine"""
        if not CALENDAR_AVAILABLE:
            self.engine.talk("Kalender-Modul nicht verfügbar.")
            return
        
        try:
            agenda = get_today_agenda()
            if "Keine Termine" in agenda:
                self.engine.talk("Du hast heute keine Termine.")
            else:
                self.engine.talk("Hier sind deine heutigen Termine:")
                self.engine.talk(agenda)
        except Exception as e:
            self.engine.talk(f"Kalender-Fehler: {e}")
    
    def add_calendar_event(self, title: str, when: str):
        """Fügt einen Termin hinzu"""
        if not CALENDAR_AVAILABLE:
            self.engine.talk("Kalender-Modul nicht verfügbar.")
            return
        
        try:
            event = add_event(title, when)
            self.engine.talk(f"Termin '{title}' für {event.format_date()} um {event.format_time()} erstellt.")
        except Exception as e:
            self.engine.talk(f"Konnte Termin nicht erstellen: {e}")
    
    def get_next_event(self):
        """Holt den nächsten Termin"""
        if not CALENDAR_AVAILABLE:
            self.engine.talk("Kalender-Modul nicht verfügbar.")
            return
        
        try:
            event = get_next_appointment()
            if event:
                self.engine.talk(f"Dein nächster Termin ist {event.title} am {event.format_date()} um {event.format_time()}.")
            else:
                self.engine.talk("Du hast keine anstehenden Termine.")
        except Exception as e:
            self.engine.talk(f"Fehler: {e}")
    
    # === Notes ===
    
    def create_note(self, content: str):
        """Erstellt eine Notiz"""
        if not NOTES_AVAILABLE:
            self.engine.talk("Notiz-Modul nicht verfügbar.")
            return
        
        try:
            note = quick_note(content)
            self.engine.talk(f"Notiz erstellt: {note.title}")
        except Exception as e:
            self.engine.talk(f"Konnte Notiz nicht erstellen: {e}")
    
    def search_in_notes(self, query: str):
        """Sucht in Notizen"""
        if not NOTES_AVAILABLE:
            self.engine.talk("Notiz-Modul nicht verfügbar.")
            return
        
        try:
            results = search_notes(query)
            if results:
                self.engine.talk(f"Ich habe {len(results)} Notizen gefunden:")
                for note in results[:3]:
                    self.engine.talk(f"- {note.title}")
            else:
                self.engine.talk(f"Keine Notizen zu '{query}' gefunden.")
        except Exception as e:
            self.engine.talk(f"Suche fehlgeschlagen: {e}")
    
    def list_recent_notes(self):
        """Listet letzte Notizen"""
        if not NOTES_AVAILABLE:
            self.engine.talk("Notiz-Modul nicht verfügbar.")
            return
        
        try:
            notes = get_recent_notes(5)
            if notes:
                self.engine.talk("Hier sind deine letzten Notizen:")
                for note in notes:
                    self.engine.talk(f"- {note.title}")
            else:
                self.engine.talk("Du hast noch keine Notizen.")
        except Exception as e:
            self.engine.talk(f"Fehler: {e}")
    
    # === Finance ===
    
    def get_stock_price(self, symbol: str):
        """Holt Aktienkurs"""
        if not FINANCE_AVAILABLE:
            self.engine.talk(f"Öffne Aktiensuche für {symbol}...")
            webbrowser.open(f"https://www.google.com/finance/quote/{symbol}")
            return
        
        try:
            quote = get_stock(symbol.upper())
            if quote:
                direction = "gestiegen" if quote.change >= 0 else "gefallen"
                self.engine.talk(
                    f"{symbol.upper()} steht bei {quote.price:.2f} Dollar, "
                    f"{direction} um {abs(quote.change_percent):.2f} Prozent."
                )
            else:
                self.engine.talk(f"Konnte keinen Kurs für {symbol} finden.")
        except Exception as e:
            self.engine.talk(f"Fehler beim Abrufen: {e}")
    
    def get_crypto_price(self, symbol: str):
        """Holt Kryptokurs"""
        if not FINANCE_AVAILABLE:
            webbrowser.open(f"https://www.coingecko.com/de/munze/{symbol.lower()}")
            return
        
        try:
            crypto = get_crypto(symbol.upper())
            if crypto:
                direction = "gestiegen" if crypto['change_24h'] >= 0 else "gefallen"
                self.engine.talk(
                    f"{symbol.upper()} steht bei {crypto['price_eur']:.2f} Euro, "
                    f"{direction} um {abs(crypto['change_24h']):.2f} Prozent in 24 Stunden."
                )
            else:
                self.engine.talk(f"Konnte keinen Kurs für {symbol} finden.")
        except Exception as e:
            self.engine.talk(f"Fehler: {e}")
    
    def get_portfolio_summary(self):
        """Holt Portfolio-Zusammenfassung"""
        if not FINANCE_AVAILABLE:
            self.engine.talk("Finanz-Modul nicht verfügbar.")
            return
        
        try:
            portfolio = get_portfolio()
            if portfolio['position_count'] > 0:
                direction = "im Plus" if portfolio['total_profit_loss'] >= 0 else "im Minus"
                self.engine.talk(
                    f"Dein Portfolio hat {portfolio['position_count']} Positionen "
                    f"mit einem Gesamtwert von {portfolio['total_value']:.2f} Euro. "
                    f"Du bist {direction} mit {abs(portfolio['total_profit_loss']):.2f} Euro "
                    f"oder {abs(portfolio['total_profit_loss_percent']):.1f} Prozent."
                )
            else:
                self.engine.talk("Dein Portfolio ist leer.")
        except Exception as e:
            self.engine.talk(f"Fehler: {e}")
    
    def get_market_overview(self):
        """Holt Marktübersicht"""
        if not FINANCE_AVAILABLE:
            webbrowser.open("https://www.google.com/finance")
            return
        
        try:
            manager = get_finance_manager()
            overview = manager.get_market_overview()
            
            if overview:
                self.engine.talk("Hier ist die Marktübersicht:")
                for index, data in overview.items():
                    direction = "plus" if data['change'] >= 0 else "minus"
                    self.engine.talk(
                        f"{index}: {data['price']:.0f} Punkte, "
                        f"{direction} {abs(data['change_percent']):.2f} Prozent."
                    )
            else:
                self.engine.talk("Konnte Marktdaten nicht laden.")
        except Exception as e:
            self.engine.talk(f"Fehler: {e}")


# =============================================================================
# BASIC FEATURES
# =============================================================================

class BasicFeatures:
    """Basis-Features"""
    
    def __init__(self, engine: UltronEngine):
        self.engine = engine
    
    def get_time(self):
        """Sagt die Uhrzeit"""
        current_time = datetime.datetime.now().strftime('%H:%M')
        self.engine.talk(f"Es ist {current_time} Uhr")
    
    def get_date(self):
        """Sagt das Datum"""
        today = datetime.datetime.now()
        weekdays = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]
        months = ["Januar", "Februar", "März", "April", "Mai", "Juni", 
                  "Juli", "August", "September", "Oktober", "November", "Dezember"]
        
        weekday = weekdays[today.weekday()]
        month = months[today.month - 1]
        self.engine.talk(f"Heute ist {weekday}, der {today.day}. {month} {today.year}")
    
    def get_battery(self):
        """Zeigt Akkustand"""
        battery = psutil.sensors_battery()
        if battery:
            status = "und lädt" if battery.power_plugged else "auf Batterie"
            self.engine.talk(f"Der Akku ist bei {battery.percent} Prozent {status}")
        else:
            self.engine.talk("Konnte Batteriestatus nicht ermitteln")
    
    def set_brightness(self, level: int):
        """Setzt Helligkeit"""
        if BRIGHTNESS_AVAILABLE:
            try:
                sbc.set_brightness(level)
                self.engine.talk(f"Helligkeit auf {level} Prozent gesetzt")
            except:
                self.engine.talk("Konnte Helligkeit nicht ändern")
        else:
            self.engine.talk("Helligkeitssteuerung nicht verfügbar")
    
    def search_google(self, query: str):
        """Google Suche"""
        self.engine.talk(f"Suche nach {query}")
        webbrowser.open(f"https://www.google.com/search?q={query}")
    
    def search_wikipedia(self, query: str):
        """Wikipedia Suche"""
        try:
            wikipedia.set_lang("de")
            result = wikipedia.summary(query, sentences=2)
            self.engine.talk(result)
        except:
            self.engine.talk("Konnte nichts dazu finden")
    
    def play_youtube(self, query: str):
        """YouTube Video spielen"""
        if PYWHATKIT_AVAILABLE:
            self.engine.talk(f"Spiele {query} auf YouTube")
            pywhatkit.playonyt(query)
        else:
            url = f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}"
            webbrowser.open(url)
            self.engine.talk(f"Öffne YouTube Suche für {query}")
    
    def open_website(self, site: str):
        """Öffnet Website"""
        sites = {
            "youtube": "youtube.com",
            "google": "google.com",
            "instagram": "instagram.com",
            "twitter": "twitter.com",
            "github": "github.com",
            "netflix": "netflix.com",
            "amazon": "amazon.de",
        }
        url = sites.get(site.lower(), f"{site}.com")
        webbrowser.open(f"https://www.{url}")
        self.engine.talk(f"Öffne {site}")
    
    def tell_joke(self):
        """Erzählt einen Witz"""
        try:
            joke = pyjokes.get_joke(language='de')
        except:
            joke = pyjokes.get_joke(language='en')
        self.engine.talk(joke)
    
    def calculate(self, expression: str):
        """Berechnet"""
        try:
            expression = expression.replace("plus", "+").replace("minus", "-")
            expression = expression.replace("mal", "*").replace("geteilt durch", "/")
            expression = expression.replace("hoch", "**")
            
            # Sichere Auswertung
            allowed = set("0123456789+-*/.() ")
            if all(c in allowed for c in expression):
                result = eval(expression)
                self.engine.talk(f"Das Ergebnis ist {result}")
            else:
                self.engine.talk("Ungültiger Ausdruck")
        except:
            self.engine.talk("Konnte nicht berechnen")
    
    def open_app(self, app_name: str):
        """Öffnet eine App"""
        apps = {
            "chrome": "chrome",
            "firefox": "firefox",
            "notepad": "notepad",
            "rechner": "calc",
            "calculator": "calc",
            "explorer": "explorer",
            "terminal": "cmd",
            "word": "winword",
            "excel": "excel",
            "spotify": "spotify",
            "discord": "discord",
            "steam": "steam",
            "code": "code",
            "vs code": "code",
        }
        
        app = apps.get(app_name.lower(), app_name)
        try:
            subprocess.Popen(app, shell=True)
            self.engine.talk(f"Öffne {app_name}")
        except:
            self.engine.talk(f"Konnte {app_name} nicht öffnen")


# =============================================================================
# MAIN ULTRON CLASS
# =============================================================================

class ULTRON:
    """Haupt-ULTRON Klasse v2.0"""
    
    def __init__(self):
        self.config = UltronConfig()
        self.engine = UltronEngine(self.config)
        self.basic = BasicFeatures(self.engine)
        self.advanced = AdvancedFeatures(self.engine)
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
        
        self.engine.talk(f"{greeting}! Ich bin {self.config.ASSISTANT_NAME} Version 2. "
                        "Jetzt mit KI-Integration, Web-Recherche, Kalender, Notizen und Finanzen. "
                        "Wie kann ich dir helfen?")
    
    def show_capabilities(self):
        """Zeigt alle Fähigkeiten"""
        capabilities = """
        
🤖 ULTRON v2.0 - Verfügbare Befehle:

📱 BASICS:
  • "wie spät ist es" - Uhrzeit
  • "welcher tag" - Datum
  • "akku" - Batteriestatus
  • "helligkeit 50" - Bildschirmhelligkeit

🌐 WEB:
  • "suche nach [thema]" - Google Suche
  • "wikipedia [thema]" - Wikipedia
  • "youtube [video]" - YouTube
  • "öffne [website]" - Website öffnen

🧠 KI (NEU!):
  • "frag [frage]" - KI-Frage stellen
  • "erkläre [thema]" - KI-Erklärung
  • "wechsle zu claude/gpt/ollama" - KI wechseln

🔍 RECHERCHE (NEU!):
  • "recherchiere [thema]" - Web-Recherche
  • "nachrichten" - Aktuelle News
  • "tech news" - Tech-Nachrichten

📅 KALENDER (NEU!):
  • "termine heute" - Heutige Termine
  • "nächster termin" - Nächster Termin
  • "termin [titel] [wann]" - Termin erstellen

📝 NOTIZEN (NEU!):
  • "notiz [text]" - Schnellnotiz
  • "suche notiz [thema]" - In Notizen suchen
  • "letzte notizen" - Letzte Notizen

💰 FINANZEN (NEU!):
  • "aktie [symbol]" - Aktienkurs
  • "bitcoin" / "ethereum" - Kryptokurs
  • "portfolio" - Portfolio-Übersicht
  • "markt" - Marktübersicht

😂 SPASS:
  • "witz" - Witz erzählen
  • "rechne [ausdruck]" - Berechnen

🛑 STEUERUNG:
  • "beenden" - ULTRON beenden
  • "hilfe" - Diese Liste zeigen

        """
        print(capabilities)
        self.engine.talk("Ich habe die Liste der Befehle in der Konsole angezeigt.")
    
    def process_command(self, command: str) -> bool:
        """Verarbeitet einen Befehl"""
        
        if not command:
            return True
        
        # === BEENDEN ===
        if any(word in command for word in ['beenden', 'tschüss', 'auf wiedersehen', 'exit']):
            self.engine.talk("Auf Wiedersehen! Bis zum nächsten Mal.")
            return False
        
        # === HILFE ===
        elif any(word in command for word in ['hilfe', 'help', 'was kannst du', 'befehle']):
            self.show_capabilities()
        
        # === KI FRAGEN ===
        elif command.startswith('frag ') or command.startswith('frage '):
            question = command.replace('frag ', '').replace('frage ', '').strip()
            self.advanced.ask_ai_question(question)
        
        elif command.startswith('erkläre ') or command.startswith('erklär '):
            topic = command.replace('erkläre ', '').replace('erklär ', '').strip()
            self.advanced.ask_ai_question(f"Erkläre mir {topic}")
        
        elif 'wechsle zu' in command or 'wechsel zu' in command:
            provider = command.split('zu')[-1].strip()
            self.advanced.change_ai_provider(provider)
        
        # === WEB RECHERCHE ===
        elif command.startswith('recherchiere ') or command.startswith('recherche '):
            query = command.replace('recherchiere ', '').replace('recherche ', '').strip()
            self.advanced.web_research(query)
        
        elif any(word in command for word in ['nachrichten', 'news', 'schlagzeilen']):
            if 'tech' in command:
                self.advanced.get_news("tech")
            else:
                self.advanced.get_news()
        
        # === KALENDER ===
        elif any(word in command for word in ['termine heute', 'heutige termine', 'mein tag']):
            self.advanced.get_todays_events()
        
        elif 'nächster termin' in command or 'nächsten termin' in command:
            self.advanced.get_next_event()
        
        elif command.startswith('termin '):
            # Extrahiere Titel und Zeit
            parts = command.replace('termin ', '').strip()
            # Versuche "morgen um 15 uhr meeting" zu parsen
            if ' um ' in parts or 'morgen' in parts or 'heute' in parts:
                # Einfache Extraktion
                self.advanced.add_calendar_event(parts, parts)
            else:
                self.engine.talk("Bitte sage wann der Termin sein soll, z.B. 'Termin Meeting morgen um 15 Uhr'")
        
        # === NOTIZEN ===
        elif command.startswith('notiz ') or command.startswith('merke '):
            content = command.replace('notiz ', '').replace('merke ', '').strip()
            self.advanced.create_note(content)
        
        elif 'suche notiz' in command or 'finde notiz' in command:
            query = command.replace('suche notiz', '').replace('finde notiz', '').strip()
            self.advanced.search_in_notes(query)
        
        elif 'letzte notizen' in command or 'meine notizen' in command:
            self.advanced.list_recent_notes()
        
        # === FINANZEN ===
        elif command.startswith('aktie ') or command.startswith('kurs '):
            symbol = command.replace('aktie ', '').replace('kurs ', '').strip().upper()
            self.advanced.get_stock_price(symbol)
        
        elif any(crypto in command for crypto in ['bitcoin', 'btc', 'ethereum', 'eth', 'dogecoin', 'doge']):
            crypto_map = {
                'bitcoin': 'BTC', 'btc': 'BTC',
                'ethereum': 'ETH', 'eth': 'ETH',
                'dogecoin': 'DOGE', 'doge': 'DOGE'
            }
            for name, symbol in crypto_map.items():
                if name in command:
                    self.advanced.get_crypto_price(symbol)
                    break
        
        elif 'portfolio' in command:
            self.advanced.get_portfolio_summary()
        
        elif 'markt' in command or 'börse' in command:
            self.advanced.get_market_overview()
        
        # === BASIC FEATURES ===
        elif any(word in command for word in ['uhrzeit', 'wie spät', 'zeit']):
            self.basic.get_time()
        
        elif any(word in command for word in ['datum', 'welcher tag']):
            self.basic.get_date()
        
        elif any(word in command for word in ['akku', 'batterie']):
            self.basic.get_battery()
        
        elif 'helligkeit' in command:
            numbers = re.findall(r'\d+', command)
            if numbers:
                self.basic.set_brightness(int(numbers[0]))
        
        elif command.startswith('suche ') or command.startswith('google '):
            query = command.replace('suche ', '').replace('google ', '').strip()
            self.basic.search_google(query)
        
        elif command.startswith('wikipedia '):
            query = command.replace('wikipedia ', '').strip()
            self.basic.search_wikipedia(query)
        
        elif any(word in command for word in ['spiel', 'youtube']):
            query = re.sub(r'(spiel|auf youtube|youtube)', '', command).strip()
            if query:
                self.basic.play_youtube(query)
        
        elif command.startswith('öffne '):
            target = command.replace('öffne ', '').strip()
            if any(site in target for site in ['youtube', 'google', 'instagram', 'twitter', 'github', 'netflix', 'amazon']):
                self.basic.open_website(target)
            else:
                self.basic.open_app(target)
        
        elif 'witz' in command:
            self.basic.tell_joke()
        
        elif any(word in command for word in ['rechne', 'berechne']):
            expression = re.sub(r'(rechne|berechne)', '', command).strip()
            self.basic.calculate(expression)
        
        # === BEGRÜSSUNG ===
        elif any(word in command for word in ['hallo', 'hi', 'hey']):
            responses = ["Hallo!", "Hi! Wie kann ich helfen?", "Hey! Was gibt's?"]
            self.engine.talk(random.choice(responses))
        
        elif 'danke' in command:
            responses = ["Gerne!", "Kein Problem!", "Immer wieder gerne!"]
            self.engine.talk(random.choice(responses))
        
        elif 'wer bist du' in command:
            self.engine.talk(f"Ich bin {self.config.ASSISTANT_NAME}, dein persönlicher KI-Assistent mit erweiterten Fähigkeiten.")
        
        # === UNBEKANNT → KI FRAGEN ===
        else:
            # Wenn LLM verfügbar, frage die KI
            if LLM_AVAILABLE:
                self.engine.talk("Lass mich nachdenken...")
                self.advanced.ask_ai_question(command)
            else:
                self.engine.talk("Das habe ich nicht verstanden. Sage 'Hilfe' für eine Liste der Befehle.")
        
        return True
    
    def run(self):
        """Startet ULTRON"""
        self.running = True
        self.greet()
        
        print("\n" + "=" * 60)
        print(f"🔴 {self.config.ASSISTANT_NAME} v2.0 ist aktiv!")
        print("   Sage einen Befehl oder 'Hilfe' für alle Optionen")
        print("=" * 60 + "\n")
        
        # Zeige Status der Module
        modules_status = {
            "🧠 LLM/KI": LLM_AVAILABLE,
            "🔍 Web Research": RESEARCH_AVAILABLE,
            "📅 Kalender": CALENDAR_AVAILABLE,
            "📝 Notizen": NOTES_AVAILABLE,
            "💰 Finanzen": FINANCE_AVAILABLE
        }
        
        print("Module Status:")
        for module, available in modules_status.items():
            status = "✅" if available else "❌"
            print(f"  {status} {module}")
        print()
        
        while self.running:
            try:
                command = self.engine.listen()
                
                if self.config.USE_WAKE_WORD and self.config.WAKE_WORD not in command:
                    continue
                
                command = command.replace(self.config.WAKE_WORD, '').strip()
                
                if not self.process_command(command):
                    self.running = False
                    break
            
            except KeyboardInterrupt:
                self.engine.talk("Auf Wiedersehen!")
                break
            except Exception as e:
                print(f"❌ Fehler: {e}")
                continue


# =============================================================================
# ENTRY POINT
# =============================================================================

if __name__ == "__main__":
    print("""
    ██╗   ██╗██╗  ████████╗██████╗  ██████╗ ███╗   ██╗
    ██║   ██║██║  ╚══██╔══╝██╔══██╗██╔═══██╗████╗  ██║
    ██║   ██║██║     ██║   ██████╔╝██║   ██║██╔██╗ ██║
    ██║   ██║██║     ██║   ██╔══██╗██║   ██║██║╚██╗██║
    ╚██████╔╝███████╗██║   ██║  ██║╚██████╔╝██║ ╚████║
     ╚═════╝ ╚══════╝╚═╝   ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═══╝
                        v2.0                          
    
    Starting ULTRON AI Assistant with Advanced Features...
    """)
    
    ultron = ULTRON()
    
    try:
        ultron.run()
    except Exception as e:
        print(f"\n❌ Fatal Error: {e}")
        raise
