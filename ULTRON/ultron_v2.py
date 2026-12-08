# -*- coding: utf-8 -*-
"""
 _   _ _   _____ ____   ___  _   _
| | | | | |_   _|  _ \ / _ \| \ | |
| | | | |   | | | |_) | | | |  \| |
| | | | |   | | |  _ <| | | |     |
| |_| | |___| | | | \ \ |_| | |\  |
 \___/|_____|_| |_|  \_\___/|_| \_|
                                                   
ULTRON AI v2.0 - Advanced Desktop Voice Assistant
With LLM Integration, Web Research, Calendar, Notes, Finance & More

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
    """Prueft und installiert fehlende Dependencies"""
    required = [
        'psutil', 'pyjokes', 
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
import psutil
import pyjokes
import wikipedia
import requests
from bs4 import BeautifulSoup

# Text-to-Speech (OPTIONAL - may fail on some Windows setups)
TTS_AVAILABLE = False
try:
    import pyttsx3
    # Test if it actually works
    _test_engine = pyttsx3.init()
    _test_engine.stop()
    del _test_engine
    TTS_AVAILABLE = True
except Exception as e:
    print(f"[INFO] Text-to-Speech nicht verfuegbar: {e}")
    print("[INFO] ULTRON laeuft im Text-only Modus.")

# Speech Recognition (OPTIONAL)
STT_AVAILABLE = False
try:
    import speech_recognition as sr
    STT_AVAILABLE = True
except ImportError:
    print("[INFO] Speech Recognition nicht installiert.")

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

# =============================================================================
# ULTRON MODULES (Advanced Features)
# =============================================================================

# LLM Integration
try:
    from modules.llm_integration import get_llm_manager, ask_ai
    LLM_AVAILABLE = True
except ImportError:
    LLM_AVAILABLE = False
    print("[INFO] LLM module not loaded - API keys needed")

# Web Research
try:
    from modules.web_research import get_research_manager, quick_research, get_latest_news
    RESEARCH_AVAILABLE = True
except ImportError:
    RESEARCH_AVAILABLE = False
    print("[INFO] Web research module not loaded")

# Calendar
try:
    from modules.calendar_integration import get_calendar_manager, add_event, get_today_agenda, get_next_appointment
    CALENDAR_AVAILABLE = True
except ImportError:
    CALENDAR_AVAILABLE = False
    print("[INFO] Calendar module not loaded")

# Notes System
try:
    from modules.notes_system import get_notes_manager, quick_note, search_notes, get_recent_notes
    NOTES_AVAILABLE = True
except ImportError:
    NOTES_AVAILABLE = False
    print("[INFO] Notes module not loaded")

# Finance Tracker
try:
    from modules.finance_tracker import get_finance_manager, get_stock, get_crypto, get_portfolio
    FINANCE_AVAILABLE = True
except ImportError:
    FINANCE_AVAILABLE = False
    print("[INFO] Finance module not loaded")

# Email Manager
try:
    from modules.email_manager import get_email_manager, send_email, check_emails, inbox_summary
    EMAIL_AVAILABLE = True
except ImportError:
    EMAIL_AVAILABLE = False
    print("[INFO] Email module not loaded")

# Smart Home
try:
    from modules.smart_home import get_smart_home, licht_an, licht_aus, szene, guten_morgen, gute_nacht
    SMART_HOME_AVAILABLE = True
except ImportError:
    SMART_HOME_AVAILABLE = False
    print("[INFO] Smart Home module not loaded")

# Spotify
try:
    from modules.spotify_control import get_spotify, musik_play, musik_pause, spiele_lied, was_laeuft
    SPOTIFY_AVAILABLE = True
except ImportError:
    SPOTIFY_AVAILABLE = False
    print("[INFO] Spotify module not loaded")

# System Control
try:
    from modules.system_control import get_system, oeffne, schliesse, system_status, lautstaerke, sperren
    SYSTEM_AVAILABLE = True
except ImportError:
    SYSTEM_AVAILABLE = False
    print("[INFO] System Control module not loaded")

# Weather
try:
    from modules.weather import get_weather_service, wetter, vorhersage, temperatur, regenschirm
    WEATHER_AVAILABLE = True
except ImportError:
    WEATHER_AVAILABLE = False
    print("[INFO] Weather module not loaded")

# Translator
try:
    from modules.translator import get_translator, uebersetze, auf_englisch, auf_deutsch
    TRANSLATOR_AVAILABLE = True
except ImportError:
    TRANSLATOR_AVAILABLE = False
    print("[INFO] Translator module not loaded")

# Reminders
try:
    from modules.reminder import get_reminder_manager, erinnere_mich, timer, alarm, pomodoro
    REMINDER_AVAILABLE = True
except ImportError:
    REMINDER_AVAILABLE = False
    print("[INFO] Reminder module not loaded")

# Clipboard
try:
    from modules.clipboard_manager import get_clipboard, kopiere, einfuegen, clipboard_historie
    CLIPBOARD_AVAILABLE = True
except ImportError:
    CLIPBOARD_AVAILABLE = False
    print("[INFO] Clipboard module not loaded")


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
    USE_VOICE = True  # False = Text-Modus
    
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
    """Haupt-Engine fuer ULTRON"""
    
    def __init__(self, config: UltronConfig = None, use_voice: bool = True):
        self.config = config or UltronConfig()
        self.config.ensure_dirs()
        
        # Check if voice is actually possible
        if use_voice and not (TTS_AVAILABLE and STT_AVAILABLE):
            print("[!] Voice-Modus nicht moeglich (TTS/STT fehlt)")
            print("[*] Wechsle automatisch zu Text-Modus...")
            use_voice = False
        
        self.use_voice = use_voice
        self.engine = None
        self.listener = None
        
        # Initialize Speech Recognition if available and wanted
        if use_voice and STT_AVAILABLE:
            self.listener = sr.Recognizer()
        
        # Initialize Text-to-Speech if available
        if TTS_AVAILABLE:
            try:
                self.engine = pyttsx3.init()
                voices = self.engine.getProperty('voices')
                
                # Deutsche Stimme finden
                for voice in voices:
                    if 'german' in voice.name.lower() or 'de' in voice.id.lower():
                        self.engine.setProperty('voice', voice.id)
                        break
                
                self.engine.setProperty('rate', self.config.VOICE_RATE)
                self.engine.setProperty('volume', self.config.VOICE_VOLUME)
            except Exception as e:
                print(f"[!] TTS Init Fehler: {e}")
                self.engine = None
    
    def talk(self, text: str):
        """Spricht Text oder gibt ihn nur aus"""
        print(f"[{self.config.ASSISTANT_NAME}]: {text}")
        
        # Only speak if TTS is available AND voice mode is on
        if self.use_voice and self.engine is not None:
            try:
                self.engine.say(text)
                self.engine.runAndWait()
            except Exception as e:
                # TTS failed, just continue without speech
                pass
    
    def listen(self) -> str:
        """Hoert auf Spracheingabe oder liest Text"""
        if not self.use_voice:
            # Text-Modus
            try:
                user_input = input("\nDu: ").strip()
                return user_input.lower()
            except EOFError:
                return "beenden"
        
        # Voice-Modus
        if self.listener is None:
            # Fallback to text mode
            try:
                user_input = input("\nDu: ").strip()
                return user_input.lower()
            except EOFError:
                return "beenden"
        
        with sr.Microphone() as source:
            print("\n[*] Listening...")
            self.listener.pause_threshold = 1
            self.listener.adjust_for_ambient_noise(source, duration=0.5)
            
            try:
                audio = self.listener.listen(source, timeout=5, phrase_time_limit=15)
            except sr.WaitTimeoutError:
                return ""
        
        try:
            print("[*] Recognizing...")
            query = self.listener.recognize_google(audio, language=self.config.RECOGNITION_LANGUAGE)
            print(f"Du: {query}")
            return query.lower()
        except sr.UnknownValueError:
            return ""
        except sr.RequestError as e:
            print(f"[!] API Error: {e}")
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
            self.engine.talk("KI-Modul nicht verfuegbar. Bitte API Keys konfigurieren.")
            return
        
        self.engine.talk("Lass mich nachdenken...")
        
        try:
            response = ask_ai(question)
            self.engine.talk(response)
        except Exception as e:
            self.engine.talk(f"Fehler bei KI-Anfrage: {str(e)}")
    
    # === Web Research ===
    
    def web_research(self, topic: str):
        """Recherchiert im Internet"""
        if not RESEARCH_AVAILABLE:
            self.engine.talk("Research-Modul nicht verfuegbar.")
            return
        
        self.engine.talk(f"Ich recherchiere zu {topic}...")
        
        try:
            result = quick_research(topic)
            self.engine.talk(result)
        except Exception as e:
            self.engine.talk(f"Recherche-Fehler: {str(e)}")
    
    def get_news(self, topic: str = None):
        """Holt aktuelle Nachrichten"""
        if not RESEARCH_AVAILABLE:
            self.engine.talk("Research-Modul nicht verfuegbar.")
            return
        
        self.engine.talk("Ich hole die neuesten Nachrichten...")
        
        try:
            news = get_latest_news(topic)
            self.engine.talk(news)
        except Exception as e:
            self.engine.talk(f"News-Fehler: {str(e)}")
    
    # === Calendar ===
    
    def calendar_today(self):
        """Zeigt heutige Termine"""
        if not CALENDAR_AVAILABLE:
            self.engine.talk("Kalender-Modul nicht verfuegbar.")
            return
        
        try:
            agenda = get_today_agenda()
            self.engine.talk(agenda)
        except Exception as e:
            self.engine.talk(f"Kalender-Fehler: {str(e)}")
    
    def calendar_next(self):
        """Zeigt naechsten Termin"""
        if not CALENDAR_AVAILABLE:
            self.engine.talk("Kalender-Modul nicht verfuegbar.")
            return
        
        try:
            appointment = get_next_appointment()
            self.engine.talk(appointment)
        except Exception as e:
            self.engine.talk(f"Kalender-Fehler: {str(e)}")
    
    def calendar_add(self, title: str, date_str: str, time_str: str = None):
        """Fuegt Termin hinzu"""
        if not CALENDAR_AVAILABLE:
            self.engine.talk("Kalender-Modul nicht verfuegbar.")
            return
        
        try:
            result = add_event(title, date_str, time_str)
            self.engine.talk(result)
        except Exception as e:
            self.engine.talk(f"Fehler beim Hinzufuegen: {str(e)}")
    
    # === Notes ===
    
    def create_note(self, content: str, title: str = None):
        """Erstellt eine Notiz"""
        if not NOTES_AVAILABLE:
            self.engine.talk("Notiz-Modul nicht verfuegbar.")
            return
        
        try:
            result = quick_note(content, title)
            self.engine.talk(result)
        except Exception as e:
            self.engine.talk(f"Notiz-Fehler: {str(e)}")
    
    def find_notes(self, query: str):
        """Sucht in Notizen"""
        if not NOTES_AVAILABLE:
            self.engine.talk("Notiz-Modul nicht verfuegbar.")
            return
        
        try:
            results = search_notes(query)
            self.engine.talk(results)
        except Exception as e:
            self.engine.talk(f"Such-Fehler: {str(e)}")
    
    # === Finance ===
    
    def stock_price(self, symbol: str):
        """Holt Aktienkurs"""
        if not FINANCE_AVAILABLE:
            self.engine.talk("Finanz-Modul nicht verfuegbar.")
            return
        
        try:
            info = get_stock(symbol)
            self.engine.talk(info)
        except Exception as e:
            self.engine.talk(f"Aktien-Fehler: {str(e)}")
    
    def crypto_price(self, symbol: str):
        """Holt Kryptokurs"""
        if not FINANCE_AVAILABLE:
            self.engine.talk("Finanz-Modul nicht verfuegbar.")
            return
        
        try:
            info = get_crypto(symbol)
            self.engine.talk(info)
        except Exception as e:
            self.engine.talk(f"Krypto-Fehler: {str(e)}")
    
    # === Email ===
    
    def check_inbox(self):
        """Prueft Posteingang"""
        if not EMAIL_AVAILABLE:
            self.engine.talk("Email-Modul nicht verfuegbar.")
            return
        
        try:
            summary = inbox_summary()
            self.engine.talk(summary)
        except Exception as e:
            self.engine.talk(f"Email-Fehler: {str(e)}")
    
    def send_email_message(self, to: str, subject: str, body: str):
        """Sendet Email"""
        if not EMAIL_AVAILABLE:
            self.engine.talk("Email-Modul nicht verfuegbar.")
            return
        
        try:
            result = send_email(to, subject, body)
            self.engine.talk(result)
        except Exception as e:
            self.engine.talk(f"Sende-Fehler: {str(e)}")
    
    # === Smart Home ===
    
    def smart_light_on(self, room: str = None):
        """Schaltet Licht ein"""
        if not SMART_HOME_AVAILABLE:
            self.engine.talk("Smart Home nicht verfuegbar.")
            return
        
        try:
            result = licht_an(room)
            self.engine.talk(result)
        except Exception as e:
            self.engine.talk(f"Smart Home Fehler: {str(e)}")
    
    def smart_light_off(self, room: str = None):
        """Schaltet Licht aus"""
        if not SMART_HOME_AVAILABLE:
            self.engine.talk("Smart Home nicht verfuegbar.")
            return
        
        try:
            result = licht_aus(room)
            self.engine.talk(result)
        except Exception as e:
            self.engine.talk(f"Smart Home Fehler: {str(e)}")
    
    def smart_scene(self, scene_name: str):
        """Aktiviert Szene"""
        if not SMART_HOME_AVAILABLE:
            self.engine.talk("Smart Home nicht verfuegbar.")
            return
        
        try:
            result = szene(scene_name)
            self.engine.talk(result)
        except Exception as e:
            self.engine.talk(f"Smart Home Fehler: {str(e)}")
    
    # === Spotify ===
    
    def music_play(self):
        """Startet Musik"""
        if not SPOTIFY_AVAILABLE:
            self.engine.talk("Spotify nicht verfuegbar.")
            return
        
        try:
            result = musik_play()
            self.engine.talk(result)
        except Exception as e:
            self.engine.talk(f"Spotify Fehler: {str(e)}")
    
    def music_pause(self):
        """Pausiert Musik"""
        if not SPOTIFY_AVAILABLE:
            self.engine.talk("Spotify nicht verfuegbar.")
            return
        
        try:
            result = musik_pause()
            self.engine.talk(result)
        except Exception as e:
            self.engine.talk(f"Spotify Fehler: {str(e)}")
    
    def play_song(self, song_name: str):
        """Spielt bestimmten Song"""
        if not SPOTIFY_AVAILABLE:
            self.engine.talk("Spotify nicht verfuegbar.")
            return
        
        try:
            result = spiele_lied(song_name)
            self.engine.talk(result)
        except Exception as e:
            self.engine.talk(f"Spotify Fehler: {str(e)}")
    
    def whats_playing(self):
        """Was laeuft gerade"""
        if not SPOTIFY_AVAILABLE:
            self.engine.talk("Spotify nicht verfuegbar.")
            return
        
        try:
            result = was_laeuft()
            self.engine.talk(result)
        except Exception as e:
            self.engine.talk(f"Spotify Fehler: {str(e)}")
    
    # === System ===
    
    def open_app(self, app_name: str):
        """Oeffnet Anwendung"""
        if not SYSTEM_AVAILABLE:
            self.engine.talk("System Control nicht verfuegbar.")
            return
        
        try:
            result = oeffne(app_name)
            self.engine.talk(result)
        except Exception as e:
            self.engine.talk(f"System Fehler: {str(e)}")
    
    def close_app(self, app_name: str):
        """Schliesst Anwendung"""
        if not SYSTEM_AVAILABLE:
            self.engine.talk("System Control nicht verfuegbar.")
            return
        
        try:
            result = schliesse(app_name)
            self.engine.talk(result)
        except Exception as e:
            self.engine.talk(f"System Fehler: {str(e)}")
    
    def set_volume(self, level: int):
        """Setzt Lautstaerke"""
        if not SYSTEM_AVAILABLE:
            self.engine.talk("System Control nicht verfuegbar.")
            return
        
        try:
            result = lautstaerke(level)
            self.engine.talk(result)
        except Exception as e:
            self.engine.talk(f"System Fehler: {str(e)}")
    
    def get_system_status(self):
        """Zeigt Systemstatus"""
        if not SYSTEM_AVAILABLE:
            self.engine.talk("System Control nicht verfuegbar.")
            return
        
        try:
            status = system_status()
            self.engine.talk(status)
        except Exception as e:
            self.engine.talk(f"System Fehler: {str(e)}")
    
    # === Weather ===
    
    def get_weather(self, city: str = None):
        """Holt Wetter"""
        if not WEATHER_AVAILABLE:
            self.engine.talk("Wetter-Modul nicht verfuegbar.")
            return
        
        try:
            weather_info = wetter(city)
            self.engine.talk(weather_info)
        except Exception as e:
            self.engine.talk(f"Wetter Fehler: {str(e)}")
    
    def get_forecast(self, city: str = None):
        """Holt Wettervorhersage"""
        if not WEATHER_AVAILABLE:
            self.engine.talk("Wetter-Modul nicht verfuegbar.")
            return
        
        try:
            forecast_info = vorhersage(city)
            self.engine.talk(forecast_info)
        except Exception as e:
            self.engine.talk(f"Vorhersage Fehler: {str(e)}")
    
    # === Translator ===
    
    def translate_text(self, text: str, target_lang: str = "en"):
        """Uebersetzt Text"""
        if not TRANSLATOR_AVAILABLE:
            self.engine.talk("Uebersetzer nicht verfuegbar.")
            return
        
        try:
            result = uebersetze(text, target_lang)
            self.engine.talk(result)
        except Exception as e:
            self.engine.talk(f"Uebersetzungs-Fehler: {str(e)}")
    
    # === Reminders ===
    
    def set_reminder(self, message: str, time_str: str):
        """Setzt Erinnerung"""
        if not REMINDER_AVAILABLE:
            self.engine.talk("Erinnerungs-Modul nicht verfuegbar.")
            return
        
        try:
            result = erinnere_mich(message, time_str)
            self.engine.talk(result)
        except Exception as e:
            self.engine.talk(f"Erinnerungs-Fehler: {str(e)}")
    
    def set_timer(self, minutes: int):
        """Setzt Timer"""
        if not REMINDER_AVAILABLE:
            self.engine.talk("Timer nicht verfuegbar.")
            return
        
        try:
            result = timer(minutes)
            self.engine.talk(result)
        except Exception as e:
            self.engine.talk(f"Timer-Fehler: {str(e)}")
    
    def set_alarm(self, time_str: str):
        """Setzt Wecker"""
        if not REMINDER_AVAILABLE:
            self.engine.talk("Wecker nicht verfuegbar.")
            return
        
        try:
            result = alarm(time_str)
            self.engine.talk(result)
        except Exception as e:
            self.engine.talk(f"Wecker-Fehler: {str(e)}")
    
    def start_pomodoro(self, work_minutes: int = 25, break_minutes: int = 5):
        """Startet Pomodoro Timer"""
        if not REMINDER_AVAILABLE:
            self.engine.talk("Pomodoro nicht verfuegbar.")
            return
        
        try:
            result = pomodoro(work_minutes, break_minutes)
            self.engine.talk(result)
        except Exception as e:
            self.engine.talk(f"Pomodoro-Fehler: {str(e)}")
    
    # === Clipboard ===
    
    def copy_to_clipboard(self, text: str):
        """Kopiert in Zwischenablage"""
        if not CLIPBOARD_AVAILABLE:
            self.engine.talk("Clipboard nicht verfuegbar.")
            return
        
        try:
            result = kopiere(text)
            self.engine.talk(result)
        except Exception as e:
            self.engine.talk(f"Clipboard-Fehler: {str(e)}")
    
    def paste_from_clipboard(self):
        """Fuegt aus Zwischenablage ein"""
        if not CLIPBOARD_AVAILABLE:
            self.engine.talk("Clipboard nicht verfuegbar.")
            return
        
        try:
            result = einfuegen()
            self.engine.talk(result)
        except Exception as e:
            self.engine.talk(f"Clipboard-Fehler: {str(e)}")


# =============================================================================
# BASIC COMMANDS
# =============================================================================

class BasicCommands:
    """Grundlegende Befehle"""
    
    def __init__(self, engine: UltronEngine):
        self.engine = engine
    
    def greet(self):
        """Begruessung basierend auf Tageszeit"""
        hour = datetime.datetime.now().hour
        
        if 5 <= hour < 12:
            greeting = "Guten Morgen"
        elif 12 <= hour < 18:
            greeting = "Guten Tag"
        elif 18 <= hour < 22:
            greeting = "Guten Abend"
        else:
            greeting = "Gute Nacht"
        
        self.engine.talk(f"{greeting}! Ich bin {self.engine.config.ASSISTANT_NAME}. Wie kann ich helfen?")
    
    def tell_time(self):
        """Sagt die aktuelle Uhrzeit"""
        now = datetime.datetime.now()
        time_str = now.strftime("%H:%M")
        self.engine.talk(f"Es ist {time_str} Uhr.")
    
    def tell_date(self):
        """Sagt das aktuelle Datum"""
        now = datetime.datetime.now()
        
        weekdays = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]
        months = ["Januar", "Februar", "Maerz", "April", "Mai", "Juni", 
                 "Juli", "August", "September", "Oktober", "November", "Dezember"]
        
        weekday = weekdays[now.weekday()]
        month = months[now.month - 1]
        
        self.engine.talk(f"Heute ist {weekday}, der {now.day}. {month} {now.year}.")
    
    def tell_joke(self):
        """Erzaehlt einen Witz"""
        try:
            joke = pyjokes.get_joke(language='de')
        except:
            joke = pyjokes.get_joke(language='en')
        self.engine.talk(joke)
    
    def wikipedia_search(self, query: str):
        """Sucht auf Wikipedia"""
        try:
            wikipedia.set_lang("de")
            result = wikipedia.summary(query, sentences=3)
            self.engine.talk(result)
        except wikipedia.exceptions.DisambiguationError as e:
            self.engine.talk(f"Mehrere Ergebnisse gefunden. Meintest du: {', '.join(e.options[:3])}?")
        except wikipedia.exceptions.PageError:
            self.engine.talk(f"Keine Wikipedia-Seite zu '{query}' gefunden.")
        except Exception as e:
            self.engine.talk(f"Wikipedia-Fehler: {str(e)}")
    
    def google_search(self, query: str):
        """Oeffnet Google-Suche"""
        url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
        webbrowser.open(url)
        self.engine.talk(f"Ich habe eine Google-Suche nach '{query}' geoeffnet.")
    
    def youtube_search(self, query: str):
        """Oeffnet YouTube-Suche"""
        url = f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}"
        webbrowser.open(url)
        self.engine.talk(f"Ich habe YouTube mit '{query}' geoeffnet.")
    
    def open_website(self, url: str):
        """Oeffnet eine Website"""
        if not url.startswith("http"):
            url = "https://" + url
        webbrowser.open(url)
        self.engine.talk(f"Website geoeffnet.")
    
    def system_info(self):
        """Zeigt Systeminformationen"""
        cpu = psutil.cpu_percent()
        memory = psutil.virtual_memory().percent
        
        self.engine.talk(f"CPU-Auslastung: {cpu}%. Arbeitsspeicher: {memory}% belegt.")
    
    def show_help(self):
        """Zeigt Hilfe an"""
        help_text = """
Hier sind einige Befehle die ich verstehe:

GRUNDLAGEN:
  - 'hallo' / 'hi' - Begruessung
  - 'wie spaet ist es' - Uhrzeit
  - 'welcher tag ist heute' - Datum
  - 'erzaehl einen witz' - Witz
  - 'hilfe' - Diese Hilfe

WEB:
  - 'suche nach [thema]' - Google-Suche
  - 'youtube [video]' - YouTube
  - 'wikipedia [thema]' - Wikipedia
  - 'oeffne [website]' - Website oeffnen

SYSTEM:
  - 'oeffne [programm]' - Programm starten
  - 'schliesse [programm]' - Programm beenden
  - 'systemstatus' - CPU/RAM Info
  - 'lautstaerke [0-100]' - Lautstaerke

SMART HOME:
  - 'licht an/aus' - Licht steuern
  - 'szene [name]' - Szene aktivieren

MUSIK:
  - 'musik abspielen/pause' - Spotify
  - 'spiele [song]' - Song abspielen
  - 'was laeuft' - Aktueller Song

PRODUKTIVITAET:
  - 'notiz [text]' - Notiz erstellen
  - 'termin [details]' - Termin erstellen
  - 'erinnere mich an [text] in [zeit]'
  - 'timer [minuten]' - Timer setzen
  - 'pomodoro' - Pomodoro starten

KI & RESEARCH:
  - 'frage [frage]' - KI fragen
  - 'recherchiere [thema]' - Web-Recherche
  - 'nachrichten' - Aktuelle News

BEENDEN:
  - 'exit' / 'beenden' / 'tschuess'
"""
        print(help_text)
        self.engine.talk("Ich habe die Hilfe angezeigt. Schau auf den Bildschirm fuer alle Befehle.")


# =============================================================================
# COMMAND PROCESSOR
# =============================================================================

class CommandProcessor:
    """Verarbeitet Befehle"""
    
    def __init__(self, engine: UltronEngine):
        self.engine = engine
        self.basic = BasicCommands(engine)
        self.advanced = AdvancedFeatures(engine)
        self.running = True
    
    def process(self, command: str) -> bool:
        """
        Verarbeitet einen Befehl.
        Returns: False wenn beenden, sonst True
        """
        if not command:
            return True
        
        command = command.lower().strip()
        
        # === Exit Commands ===
        if command in ["exit", "beenden", "quit", "tschuess", "tschuss", "auf wiedersehen", "bye"]:
            self.engine.talk("Auf Wiedersehen! Bis bald.")
            return False
        
        # === Greetings ===
        if command in ["hallo", "hi", "hey", "guten tag", "guten morgen", "guten abend"]:
            self.basic.greet()
            return True
        
        # === Time & Date ===
        if any(x in command for x in ["wie spaet", "uhrzeit", "wieviel uhr"]):
            self.basic.tell_time()
            return True
        
        if any(x in command for x in ["welcher tag", "welches datum", "datum"]):
            self.basic.tell_date()
            return True
        
        # === Jokes ===
        if any(x in command for x in ["witz", "joke", "witzig", "lachen"]):
            self.basic.tell_joke()
            return True
        
        # === Help ===
        if command in ["hilfe", "help", "befehle", "was kannst du"]:
            self.basic.show_help()
            return True
        
        # === System Info ===
        if any(x in command for x in ["systemstatus", "system info", "cpu", "ram", "arbeitsspeicher"]):
            self.basic.system_info()
            return True
        
        # === Web Search ===
        if command.startswith("suche nach ") or command.startswith("google "):
            query = command.replace("suche nach ", "").replace("google ", "")
            self.basic.google_search(query)
            return True
        
        if command.startswith("youtube "):
            query = command.replace("youtube ", "")
            self.basic.youtube_search(query)
            return True
        
        if command.startswith("wikipedia ") or command.startswith("wiki "):
            query = command.replace("wikipedia ", "").replace("wiki ", "")
            self.basic.wikipedia_search(query)
            return True
        
        if command.startswith("oeffne ") and any(x in command for x in [".com", ".de", ".org", ".net", "www"]):
            url = command.replace("oeffne ", "")
            self.basic.open_website(url)
            return True
        
        # === AI / Research ===
        if command.startswith("frage ") or command.startswith("frag "):
            question = command.replace("frage ", "").replace("frag ", "")
            self.advanced.ask_ai_question(question)
            return True
        
        if command.startswith("recherchiere ") or command.startswith("recherche "):
            topic = command.replace("recherchiere ", "").replace("recherche ", "")
            self.advanced.web_research(topic)
            return True
        
        if any(x in command for x in ["nachrichten", "news", "neuigkeiten"]):
            topic = None
            if " ueber " in command:
                topic = command.split(" ueber ")[1]
            self.advanced.get_news(topic)
            return True
        
        # === Calendar ===
        if any(x in command for x in ["termine heute", "agenda", "kalender heute"]):
            self.advanced.calendar_today()
            return True
        
        if any(x in command for x in ["naechster termin", "was steht an"]):
            self.advanced.calendar_next()
            return True
        
        # === Notes ===
        if command.startswith("notiz ") or command.startswith("note "):
            content = command.replace("notiz ", "").replace("note ", "")
            self.advanced.create_note(content)
            return True
        
        if command.startswith("suche notiz ") or command.startswith("finde notiz "):
            query = command.replace("suche notiz ", "").replace("finde notiz ", "")
            self.advanced.find_notes(query)
            return True
        
        # === Weather ===
        if any(x in command for x in ["wetter", "temperatur", "wie warm"]):
            city = None
            if " in " in command:
                city = command.split(" in ")[1]
            self.advanced.get_weather(city)
            return True
        
        if any(x in command for x in ["vorhersage", "wettervorhersage"]):
            city = None
            if " in " in command or " fuer " in command:
                parts = command.replace(" fuer ", " in ").split(" in ")
                if len(parts) > 1:
                    city = parts[1]
            self.advanced.get_forecast(city)
            return True
        
        # === Smart Home ===
        if "licht an" in command:
            room = None
            if " im " in command:
                room = command.split(" im ")[1].replace(" an", "")
            self.advanced.smart_light_on(room)
            return True
        
        if "licht aus" in command:
            room = None
            if " im " in command:
                room = command.split(" im ")[1].replace(" aus", "")
            self.advanced.smart_light_off(room)
            return True
        
        if command.startswith("szene "):
            scene = command.replace("szene ", "")
            self.advanced.smart_scene(scene)
            return True
        
        # === Spotify ===
        if any(x in command for x in ["musik abspielen", "musik starten", "play musik"]):
            self.advanced.music_play()
            return True
        
        if any(x in command for x in ["musik pause", "musik stopp", "pause musik"]):
            self.advanced.music_pause()
            return True
        
        if command.startswith("spiele ") and not "szene" in command:
            song = command.replace("spiele ", "")
            self.advanced.play_song(song)
            return True
        
        if any(x in command for x in ["was laeuft", "was spielt", "welcher song", "aktueller song"]):
            self.advanced.whats_playing()
            return True
        
        # === System Control ===
        if command.startswith("oeffne ") and not any(x in command for x in [".com", ".de", ".org"]):
            app = command.replace("oeffne ", "")
            self.advanced.open_app(app)
            return True
        
        if command.startswith("schliesse ") or command.startswith("beende "):
            app = command.replace("schliesse ", "").replace("beende ", "")
            self.advanced.close_app(app)
            return True
        
        if "lautstaerke" in command:
            # Extract number
            numbers = re.findall(r'\d+', command)
            if numbers:
                level = int(numbers[0])
                self.advanced.set_volume(level)
            else:
                self.engine.talk("Bitte gib eine Lautstaerke zwischen 0 und 100 an.")
            return True
        
        # === Timer / Reminders ===
        if command.startswith("timer "):
            numbers = re.findall(r'\d+', command)
            if numbers:
                minutes = int(numbers[0])
                self.advanced.set_timer(minutes)
            else:
                self.engine.talk("Bitte gib die Minuten fuer den Timer an.")
            return True
        
        if command.startswith("wecker ") or command.startswith("alarm "):
            time_match = re.search(r'(\d{1,2}):?(\d{2})?', command)
            if time_match:
                time_str = time_match.group(0)
                self.advanced.set_alarm(time_str)
            else:
                self.engine.talk("Bitte gib eine Uhrzeit fuer den Wecker an.")
            return True
        
        if command.startswith("erinnere mich"):
            # Parse: "erinnere mich an X in Y minuten"
            if " an " in command and " in " in command:
                parts = command.split(" an ")[1].split(" in ")
                if len(parts) >= 2:
                    message = parts[0]
                    time_str = parts[1]
                    self.advanced.set_reminder(message, time_str)
                    return True
            self.engine.talk("Bitte sage: erinnere mich an [text] in [zeit]")
            return True
        
        if "pomodoro" in command:
            self.advanced.start_pomodoro()
            return True
        
        # === Translate ===
        if command.startswith("uebersetze ") or command.startswith("translate "):
            text = command.replace("uebersetze ", "").replace("translate ", "")
            target = "en"
            if " auf englisch" in text:
                text = text.replace(" auf englisch", "")
                target = "en"
            elif " auf deutsch" in text:
                text = text.replace(" auf deutsch", "")
                target = "de"
            self.advanced.translate_text(text, target)
            return True
        
        # === Stock / Crypto ===
        if command.startswith("aktie ") or command.startswith("aktienkurs "):
            symbol = command.replace("aktie ", "").replace("aktienkurs ", "").upper()
            self.advanced.stock_price(symbol)
            return True
        
        if command.startswith("krypto ") or command.startswith("bitcoin") or command.startswith("crypto "):
            symbol = command.replace("krypto ", "").replace("crypto ", "").upper()
            if "bitcoin" in command.lower():
                symbol = "BTC"
            elif "ethereum" in command.lower():
                symbol = "ETH"
            self.advanced.crypto_price(symbol)
            return True
        
        # === Email ===
        if any(x in command for x in ["emails pruefen", "posteingang", "neue emails", "inbox"]):
            self.advanced.check_inbox()
            return True
        
        # === Fallback: Try AI if available ===
        if LLM_AVAILABLE:
            self.advanced.ask_ai_question(command)
            return True
        
        # === Unknown Command ===
        self.engine.talk("Das habe ich leider nicht verstanden. Sage 'hilfe' fuer eine Liste der Befehle.")
        return True


# =============================================================================
# MAIN ULTRON CLASS
# =============================================================================

class ULTRON:
    """Hauptklasse fuer ULTRON"""
    
    def __init__(self, use_voice: bool = True):
        self.config = UltronConfig()
        self.engine = UltronEngine(self.config, use_voice=use_voice)
        self.processor = CommandProcessor(self.engine)
    
    def run(self):
        """Startet ULTRON"""
        # Startup Banner (ASCII-safe)
        print("\n" + "=" * 50)
        print("  ULTRON AI Assistant v2.0")
        print("  Advanced Desktop Voice Assistant")
        print("=" * 50 + "\n")
        
        self.engine.talk(f"{self.config.ASSISTANT_NAME} ist bereit. Wie kann ich helfen?")
        
        # Main Loop
        while self.processor.running:
            try:
                command = self.engine.listen()
                if command:
                    self.processor.running = self.processor.process(command)
            except KeyboardInterrupt:
                print("\n[*] Interrupted by user")
                break
            except Exception as e:
                print(f"[!] Error: {e}")
                continue
        
        print("\n[*] ULTRON beendet.")


# =============================================================================
# ENTRY POINT
# =============================================================================

def main():
    """Main Entry Point"""
    print("\n" + "=" * 50)
    print("     ULTRON AI - Starte...")
    print("=" * 50)
    
    # Check for text-only mode
    use_voice = True
    
    if len(sys.argv) > 1:
        if sys.argv[1] in ["--text", "-t", "--no-voice"]:
            use_voice = False
            print("[*] Text-Modus aktiviert (per Argument)")
    
    # If voice mode requested but TTS not available, switch to text
    if use_voice and not TTS_AVAILABLE:
        print("[*] TTS nicht verfuegbar - wechsle zu Text-Modus")
        use_voice = False
    
    # Interactive mode selection (only if TTS is available)
    if TTS_AVAILABLE and use_voice:
        print("\nModus waehlen:")
        print("  1. Voice-Modus (Spracheingabe)")
        print("  2. Text-Modus (Tastatur)")
        
        try:
            choice = input("\nAuswahl (1/2) [2]: ").strip()
            if choice == "1":
                use_voice = True
            else:
                use_voice = False
        except:
            use_voice = False
    
    if not use_voice:
        print("[*] Text-Modus aktiviert. Tippe deine Befehle ein.")
    else:
        print("[*] Voice-Modus aktiviert. Sprich deine Befehle.")
    
    print()
    
    # Start ULTRON
    ultron = ULTRON(use_voice=use_voice)
    ultron.run()


if __name__ == "__main__":
    main()
