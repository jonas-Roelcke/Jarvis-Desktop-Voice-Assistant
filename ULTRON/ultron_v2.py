"""
███   █████  ██████████████  ███████ ████   ███
███   █████  ██████████████████████████████  ███
███   █████     ███   ██████████   ██████████ ███
███   █████     ███   ██████████   ██████████████
██████████████████   ███  █████████████ ██████
 ███████ ███████████   ███  ███ ███████ ███  █████
                                                   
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
    from modules.spotify_control import get_spotify, musik_play, musik_pause, spiele_lied, was_läuft
    SPOTIFY_AVAILABLE = True
except ImportError:
    SPOTIFY_AVAILABLE = False
    print("[INFO] Spotify module not loaded")

# System Control
try:
    from modules.system_control import get_system, öffne, schließe, system_status, lautstärke, sperren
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
    from modules.translator import get_translator, übersetze, auf_englisch, auf_deutsch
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
    from modules.clipboard_manager import get_clipboard, kopiere, einfügen, clipboard_historie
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
            if len(response) > 500:
                spoken = response[:500] + "... Die vollständige Antwort ist in der Konsole."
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
            self.engine.talk(f"Öffne Google Suche für {query}")
            webbrowser.open(f"https://www.google.com/search?q={query}")
            return
        
        self.engine.talk(f"Recherchiere zu {query}...")
        
        try:
            result = quick_research(query)
            if len(result) > 400:
                spoken = result[:400] + "..."
                print(f"\n📝 Vollständiges Ergebnis:\n{result}\n")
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
                    f"Du bist {direction} mit {abs(portfolio['total_profit_loss']):.2f} Euro."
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
    
    # === Email ===
    
    def check_inbox(self):
        """Prüft Posteingang"""
        if not EMAIL_AVAILABLE:
            self.engine.talk("Email-Modul nicht verfügbar.")
            return
        
        try:
            result = check_emails()
            self.engine.talk(result)
        except Exception as e:
            self.engine.talk(f"Email-Fehler: {e}")
    
    def summarize_inbox(self):
        """Fasst Posteingang zusammen"""
        if not EMAIL_AVAILABLE:
            self.engine.talk("Email-Modul nicht verfügbar.")
            return
        
        try:
            summary = inbox_summary()
            print(summary)  # Vollständig in Konsole
            self.engine.talk("Ich habe deine Emails zusammengefasst. Details sind in der Konsole.")
        except Exception as e:
            self.engine.talk(f"Fehler: {e}")
    
    # === Smart Home ===
    
    def control_lights(self, action: str, target: str = None):
        """Steuert Lichter"""
        if not SMART_HOME_AVAILABLE:
            self.engine.talk("Smart Home Modul nicht verfügbar.")
            return
        
        try:
            if action == "an":
                result = licht_an(target)
            elif action == "aus":
                result = licht_aus(target)
            else:
                result = szene(action, target)
            
            self.engine.talk(result)
        except Exception as e:
            self.engine.talk(f"Smart Home Fehler: {e}")
    
    def run_smart_routine(self, routine: str):
        """Führt Smart Home Routine aus"""
        if not SMART_HOME_AVAILABLE:
            self.engine.talk("Smart Home Modul nicht verfügbar.")
            return
        
        try:
            if routine == "morgen":
                result = guten_morgen()
            elif routine == "nacht":
                result = gute_nacht()
            else:
                result = f"Unbekannte Routine: {routine}"
            
            self.engine.talk(result)
        except Exception as e:
            self.engine.talk(f"Fehler: {e}")
    
    # === Spotify ===
    
    def control_music(self, action: str, query: str = None):
        """Steuert Musik"""
        if not SPOTIFY_AVAILABLE:
            self.engine.talk("Spotify Modul nicht verfügbar.")
            return
        
        try:
            if action == "play":
                result = musik_play()
            elif action == "pause":
                result = musik_pause()
            elif action == "spiele" and query:
                result = spiele_lied(query)
            elif action == "info":
                result = was_läuft()
            else:
                result = "Unbekannter Musik-Befehl"
            
            self.engine.talk(result)
        except Exception as e:
            self.engine.talk(f"Musik-Fehler: {e}")
    
    # === Weather ===
    
    def get_weather(self, city: str = None):
        """Holt Wetter"""
        if not WEATHER_AVAILABLE:
            self.engine.talk("Wetter-Modul nicht verfügbar.")
            return
        
        try:
            result = wetter(city)
            print(result)  # Vollständig in Konsole
            # Kurze Version sprechen
            temp = temperatur(city)
            self.engine.talk(temp)
        except Exception as e:
            self.engine.talk(f"Wetter-Fehler: {e}")
    
    def get_weather_forecast(self, city: str = None):
        """Holt Wettervorhersage"""
        if not WEATHER_AVAILABLE:
            self.engine.talk("Wetter-Modul nicht verfügbar.")
            return
        
        try:
            result = vorhersage(city)
            print(result)
            self.engine.talk("Die Wettervorhersage ist in der Konsole.")
        except Exception as e:
            self.engine.talk(f"Fehler: {e}")
    
    def check_umbrella(self, city: str = None):
        """Prüft ob Regenschirm nötig"""
        if not WEATHER_AVAILABLE:
            self.engine.talk("Wetter-Modul nicht verfügbar.")
            return
        
        try:
            result = regenschirm(city)
            self.engine.talk(result)
        except Exception as e:
            self.engine.talk(f"Fehler: {e}")
    
    # === Translator ===
    
    def translate_text(self, text: str, target_lang: str):
        """Übersetzt Text"""
        if not TRANSLATOR_AVAILABLE:
            self.engine.talk("Übersetzer-Modul nicht verfügbar.")
            return
        
        try:
            result = übersetze(text, target_lang)
            print(result)
            # Kurze Version
            if target_lang.lower() in ['englisch', 'english', 'en']:
                translated = auf_englisch(text)
            elif target_lang.lower() in ['deutsch', 'german', 'de']:
                translated = auf_deutsch(text)
            else:
                translated = übersetze(text, target_lang)
            
            self.engine.talk(f"Die Übersetzung lautet: {translated}")
        except Exception as e:
            self.engine.talk(f"Übersetzungs-Fehler: {e}")
    
    # === Reminders ===
    
    def set_reminder(self, message: str, when: str):
        """Setzt Erinnerung"""
        if not REMINDER_AVAILABLE:
            self.engine.talk("Erinnerungs-Modul nicht verfügbar.")
            return
        
        try:
            result = erinnere_mich(message, when)
            self.engine.talk(result)
        except Exception as e:
            self.engine.talk(f"Fehler: {e}")
    
    def set_timer(self, duration: str, name: str = "Timer"):
        """Setzt Timer"""
        if not REMINDER_AVAILABLE:
            self.engine.talk("Timer-Modul nicht verfügbar.")
            return
        
        try:
            result = timer(duration, name)
            self.engine.talk(result)
        except Exception as e:
            self.engine.talk(f"Fehler: {e}")
    
    def set_alarm(self, time_str: str, name: str = "Alarm"):
        """Setzt Alarm"""
        if not REMINDER_AVAILABLE:
            self.engine.talk("Alarm-Modul nicht verfügbar.")
            return
        
        try:
            result = alarm(time_str, name)
            self.engine.talk(result)
        except Exception as e:
            self.engine.talk(f"Fehler: {e}")
    
    def start_pomodoro(self):
        """Startet Pomodoro"""
        if not REMINDER_AVAILABLE:
            self.engine.talk("Pomodoro nicht verfügbar.")
            return
        
        try:
            result = pomodoro()
            self.engine.talk(result)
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
        if SYSTEM_AVAILABLE:
            result = öffne(app_name)
            self.engine.talk(result)
        else:
            # Fallback
            apps = {
                "chrome": "chrome", "firefox": "firefox", "notepad": "notepad",
                "rechner": "calc", "calculator": "calc", "explorer": "explorer",
                "terminal": "cmd", "word": "winword", "excel": "excel",
                "spotify": "spotify", "discord": "discord", "steam": "steam",
                "code": "code", "vs code": "code",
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
                        "Mit KI, Recherche, Kalender, Smart Home und mehr. "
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

🧠 KI:
  • "frag [frage]" - KI-Frage stellen
  • "erkläre [thema]" - KI-Erklärung
  • "wechsle zu claude/gpt/ollama" - KI wechseln

🔍 RECHERCHE:
  • "recherchiere [thema]" - Web-Recherche
  • "nachrichten" - Aktuelle News

📅 KALENDER:
  • "termine heute" - Heutige Termine
  • "nächster termin" - Nächster Termin
  • "termin [titel] [wann]" - Termin erstellen

📝 NOTIZEN:
  • "notiz [text]" - Schnellnotiz
  • "suche notiz [thema]" - In Notizen suchen

💰 FINANZEN:
  • "aktie [symbol]" - Aktienkurs
  • "bitcoin" / "ethereum" - Kryptokurs
  • "portfolio" - Portfolio-Übersicht

📧 EMAIL:
  • "emails prüfen" - Neue Emails
  • "posteingang" - Inbox Zusammenfassung

🏠 SMART HOME:
  • "licht an/aus" - Lichter steuern
  • "szene [name]" - Szene aktivieren
  • "guten morgen/nacht" - Routinen

🎵 MUSIK (Spotify):
  • "musik play/pause" - Wiedergabe
  • "spiele [lied]" - Lied abspielen
  • "was läuft" - Aktueller Song

🌤️ WETTER:
  • "wetter" - Aktuelles Wetter
  • "vorhersage" - Wettervorhersage
  • "regenschirm" - Brauche ich einen?

🌍 ÜBERSETZER:
  • "übersetze [text] auf englisch"

⏰ TIMER & ALARME:
  • "timer 5 minuten"
  • "alarm um 7 uhr"
  • "erinnere mich an [text] in [zeit]"
  • "pomodoro" - Pomodoro-Timer

🔧 SYSTEM:
  • "öffne [app]" - App öffnen
  • "schließe [app]" - App schließen
  • "system status" - PC-Status
  • "lautstärke 50" - Lautstärke

🎭 SPASS:
  • "witz" - Witz erzählen
  • "rechne [ausdruck]" - Berechnen

🚪 STEUERUNG:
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
            parts = command.replace('termin ', '').strip()
            if ' um ' in parts or 'morgen' in parts or 'heute' in parts:
                self.advanced.add_calendar_event(parts, parts)
            else:
                self.engine.talk("Bitte sage wann der Termin sein soll.")
        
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
            crypto_map = {'bitcoin': 'BTC', 'btc': 'BTC', 'ethereum': 'ETH', 'eth': 'ETH', 'dogecoin': 'DOGE', 'doge': 'DOGE'}
            for name, symbol in crypto_map.items():
                if name in command:
                    self.advanced.get_crypto_price(symbol)
                    break
        
        elif 'portfolio' in command:
            self.advanced.get_portfolio_summary()
        
        elif 'markt' in command or 'börse' in command:
            self.advanced.get_market_overview()
        
        # === EMAIL ===
        elif any(word in command for word in ['emails prüfen', 'email prüfen', 'neue mails']):
            self.advanced.check_inbox()
        
        elif any(word in command for word in ['posteingang', 'inbox']):
            self.advanced.summarize_inbox()
        
        # === SMART HOME ===
        elif 'licht an' in command:
            target = command.replace('licht an', '').strip() or None
            self.advanced.control_lights("an", target)
        
        elif 'licht aus' in command:
            target = command.replace('licht aus', '').strip() or None
            self.advanced.control_lights("aus", target)
        
        elif command.startswith('szene '):
            scene = command.replace('szene ', '').strip()
            self.advanced.control_lights(scene)
        
        elif 'guten morgen' in command:
            self.advanced.run_smart_routine("morgen")
        
        elif 'gute nacht' in command:
            self.advanced.run_smart_routine("nacht")
        
        # === MUSIK ===
        elif 'musik play' in command or 'musik starten' in command:
            self.advanced.control_music("play")
        
        elif 'musik pause' in command or 'musik stopp' in command:
            self.advanced.control_music("pause")
        
        elif command.startswith('spiele ') and 'youtube' not in command:
            song = command.replace('spiele ', '').strip()
            self.advanced.control_music("spiele", song)
        
        elif 'was läuft' in command or 'welcher song' in command:
            self.advanced.control_music("info")
        
        # === WETTER ===
        elif any(word in command for word in ['wetter', 'temperatur']):
            city = None
            if ' in ' in command:
                city = command.split(' in ')[-1].strip()
            self.advanced.get_weather(city)
        
        elif 'vorhersage' in command:
            city = None
            if ' in ' in command:
                city = command.split(' in ')[-1].strip()
            self.advanced.get_weather_forecast(city)
        
        elif 'regenschirm' in command or 'umbrella' in command:
            self.advanced.check_umbrella()
        
        # === ÜBERSETZER ===
        elif 'übersetze' in command or 'translate' in command:
            # "übersetze hallo auf englisch"
            parts = command.replace('übersetze ', '').replace('translate ', '')
            if ' auf ' in parts:
                text, lang = parts.rsplit(' auf ', 1)
                self.advanced.translate_text(text.strip(), lang.strip())
            else:
                self.engine.talk("Sage z.B. 'übersetze Hallo auf Englisch'")
        
        # === TIMER & ALARME ===
        elif command.startswith('timer '):
            duration = command.replace('timer ', '').strip()
            self.advanced.set_timer(duration)
        
        elif command.startswith('alarm '):
            time_str = command.replace('alarm ', '').strip()
            self.advanced.set_alarm(time_str)
        
        elif 'erinnere mich' in command:
            # "erinnere mich an meeting in 30 minuten"
            parts = command.replace('erinnere mich an ', '').replace('erinnere mich ', '')
            if ' in ' in parts:
                message, when = parts.rsplit(' in ', 1)
                self.advanced.set_reminder(message, f"in {when}")
            elif ' um ' in parts:
                message, when = parts.rsplit(' um ', 1)
                self.advanced.set_reminder(message, f"um {when}")
            else:
                self.engine.talk("Sage z.B. 'erinnere mich an Meeting in 30 Minuten'")
        
        elif 'pomodoro' in command:
            self.advanced.start_pomodoro()
        
        # === SYSTEM ===
        elif 'system status' in command or 'pc status' in command:
            if SYSTEM_AVAILABLE:
                result = system_status()
                print(result)
                self.engine.talk("System-Status ist in der Konsole.")
            else:
                self.basic.get_battery()
        
        elif 'lautstärke' in command or 'volume' in command:
            numbers = re.findall(r'\d+', command)
            if numbers and SYSTEM_AVAILABLE:
                result = lautstärke(int(numbers[0]))
                self.engine.talk(result)
        
        elif 'sperren' in command or 'lock' in command:
            if SYSTEM_AVAILABLE:
                result = sperren()
                self.engine.talk(result)
        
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
        
        elif any(word in command for word in ['youtube']):
            query = re.sub(r'(spiel|auf youtube|youtube)', '', command).strip()
            if query:
                self.basic.play_youtube(query)
        
        elif command.startswith('öffne '):
            target = command.replace('öffne ', '').strip()
            if any(site in target for site in ['youtube', 'google', 'instagram', 'twitter', 'github', 'netflix', 'amazon']):
                self.basic.open_website(target)
            else:
                self.basic.open_app(target)
        
        elif command.startswith('schließe '):
            app = command.replace('schließe ', '').strip()
            if SYSTEM_AVAILABLE:
                result = schließe(app)
                self.engine.talk(result)
            else:
                self.engine.talk("System-Modul nicht verfügbar.")
        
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
            "💰 Finanzen": FINANCE_AVAILABLE,
            "📧 Email": EMAIL_AVAILABLE,
            "🏠 Smart Home": SMART_HOME_AVAILABLE,
            "🎵 Spotify": SPOTIFY_AVAILABLE,
            "⚙️ System": SYSTEM_AVAILABLE,
            "🌤️ Wetter": WEATHER_AVAILABLE,
            "🌍 Übersetzer": TRANSLATOR_AVAILABLE,
            "⏰ Reminder": REMINDER_AVAILABLE,
            "📋 Clipboard": CLIPBOARD_AVAILABLE,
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
    ███   █████  ██████████████  ███████ ████   ███
    ███   █████  ██████████████████████████████  ███
    ███   █████     ███   ██████████   ██████████ ███
    ███   █████     ███   ██████████   ██████████████
    ██████████████████   ███  █████████████ ██████
     ███████ ███████████   ███  ███ ███████ ███  █████
                        v2.0                          
    
    Starting ULTRON AI Assistant with All Modules...
    """)
    
    ultron = ULTRON()
    
    try:
        ultron.run()
    except Exception as e:
        print(f"\n❌ Fatal Error: {e}")
        raise
