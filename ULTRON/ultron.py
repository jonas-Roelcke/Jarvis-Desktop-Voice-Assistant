"""
██╗   ██╗██╗  ████████╗██████╗  ██████╗ ███╗   ██╗
██║   ██║██║  ╚══██╔══╝██╔══██╗██╔═══██╗████╗  ██║
██║   ██║██║     ██║   ██████╔╝██║   ██║██╔██╗ ██║
██║   ██║██║     ██║   ██╔══██╗██║   ██║██║╚██╗██║
╚██████╔╝███████╗██║   ██║  ██║╚██████╔╝██║ ╚████║
 ╚═════╝ ╚══════╝╚═╝   ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═══╝
                                                   
ULTRON AI - Advanced Desktop Voice Assistant
Based on GENESIS by Gamkers - Modified for German/English Support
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


# =============================================================================
# CONFIGURATION - Passe diese Werte an!
# =============================================================================

class UltronConfig:
    """Konfiguration für ULTRON - Passe diese Werte an dein System an!"""
    
    # Name des Assistenten
    ASSISTANT_NAME = "ULTRON"
    
    # Sprache für Spracherkennung (de-DE für Deutsch, en-US für Englisch)
    RECOGNITION_LANGUAGE = "de-DE"
    
    # Pfade (passe an dein System an)
    SOUND_PATH = os.path.join(os.path.dirname(__file__), "sounds")
    WHATSAPP_PATH = None  # z.B. "C:\\Users\\DEIN_NAME\\AppData\\Local\\WhatsApp\\WhatsApp.exe"
    
    # Voice Settings
    VOICE_RATE = 171
    VOICE_VOLUME = 1.0
    
    # Aktivierungswort (optional)
    WAKE_WORD = "ultron"
    USE_WAKE_WORD = False  # Setze auf True wenn du ein Aktivierungswort willst


# =============================================================================
# CORE ENGINE
# =============================================================================

class UltronEngine:
    """Haupt-Engine für ULTRON"""
    
    def __init__(self, config: UltronConfig = None):
        self.config = config or UltronConfig()
        self.listener = sr.Recognizer()
        self.reminders = []
        
        # Text-to-Speech initialisieren
        self.engine = pyttsx3.init()
        voices = self.engine.getProperty('voices')
        
        # Versuche deutsche Stimme zu finden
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
        """Hört auf Spracheingabe und gibt den erkannten Text zurück"""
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
        """Zeigt eine Desktop-Benachrichtigung"""
        if NOTIFICATION_AVAILABLE:
            try:
                Notification(
                    title=title,
                    description=message,
                    duration=5,
                    urgency='normal'
                ).send()
            except Exception as e:
                print(f"Notification error: {e}")
        print(f"[Notification] {title}: {message}")


# =============================================================================
# FEATURES MODULE
# =============================================================================

class UltronFeatures:
    """Feature-Sammlung für ULTRON"""
    
    def __init__(self, engine: UltronEngine):
        self.engine = engine
    
    # --- Zeit & Datum ---
    
    def get_time(self):
        """Sagt die aktuelle Uhrzeit"""
        current_time = datetime.datetime.now().strftime('%H:%M')
        self.engine.talk(f"Es ist {current_time} Uhr")
        self.engine.notify("Zeit", f"Aktuelle Zeit: {current_time}")
    
    def get_date(self):
        """Sagt das aktuelle Datum"""
        today = datetime.datetime.now()
        date_str = today.strftime('%d. %B %Y')
        weekday = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"][today.weekday()]
        self.engine.talk(f"Heute ist {weekday}, der {date_str}")
    
    # --- System ---
    
    def get_battery(self):
        """Zeigt Batteriestatus"""
        battery = psutil.sensors_battery()
        if battery:
            percent = battery.percent
            plugged = "und lädt" if battery.power_plugged else "auf Batterie"
            self.engine.talk(f"Der Akku ist bei {percent} Prozent {plugged}")
            
            if percent <= 20 and not battery.power_plugged:
                self.engine.talk("Warnung: Niedriger Akkustand! Bitte Ladegerät anschließen.")
        else:
            self.engine.talk("Konnte Batteriestatus nicht ermitteln")
    
    def set_brightness(self, level: int):
        """Setzt Bildschirmhelligkeit"""
        if BRIGHTNESS_AVAILABLE:
            try:
                sbc.set_brightness(level)
                self.engine.talk(f"Helligkeit auf {level} Prozent gesetzt")
            except Exception as e:
                self.engine.talk(f"Konnte Helligkeit nicht ändern: {e}")
        else:
            self.engine.talk("Helligkeitssteuerung nicht verfügbar")
    
    # --- Web & Search ---
    
    def search_google(self, query: str):
        """Sucht auf Google"""
        self.engine.talk(f"Suche nach {query}")
        url = f"https://www.google.com/search?q={query}"
        webbrowser.open(url)
    
    def search_wikipedia(self, query: str):
        """Sucht auf Wikipedia"""
        try:
            wikipedia.set_lang("de")
            result = wikipedia.summary(query, sentences=2)
            self.engine.notify("Wikipedia", result)
            self.engine.talk(result)
        except wikipedia.exceptions.DisambiguationError as e:
            self.engine.talk(f"Mehrere Ergebnisse gefunden. Meinst du vielleicht: {e.options[0]}?")
        except wikipedia.exceptions.PageError:
            self.engine.talk("Konnte nichts dazu finden")
        except Exception as e:
            self.engine.talk(f"Wikipedia-Fehler: {e}")
    
    def play_youtube(self, query: str):
        """Spielt ein YouTube Video"""
        if PYWHATKIT_AVAILABLE:
            self.engine.talk(f"Spiele {query} auf YouTube")
            pywhatkit.playonyt(query)
        else:
            search_url = f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}"
            webbrowser.open(search_url)
            self.engine.talk(f"Öffne YouTube Suche für {query}")
    
    def open_website(self, site: str):
        """Öffnet eine Website"""
        sites = {
            "youtube": "https://www.youtube.com",
            "google": "https://www.google.com",
            "instagram": "https://www.instagram.com",
            "twitter": "https://www.twitter.com",
            "facebook": "https://www.facebook.com",
            "github": "https://www.github.com",
            "reddit": "https://www.reddit.com",
            "netflix": "https://www.netflix.com",
            "amazon": "https://www.amazon.de",
            "ebay": "https://www.ebay.de",
        }
        
        site_lower = site.lower()
        if site_lower in sites:
            webbrowser.open(sites[site_lower])
            self.engine.talk(f"Öffne {site}")
        else:
            webbrowser.open(f"https://www.{site}.com")
            self.engine.talk(f"Öffne {site}")
    
    # --- News ---
    
    def get_news(self, category: str = "general"):
        """Holt aktuelle Nachrichten"""
        self.engine.talk("Hole aktuelle Nachrichten...")
        
        # Hier könntest du eine News API einbinden
        # Für jetzt nutzen wir Web Scraping
        try:
            url = "https://www.tagesschau.de"
            response = requests.get(url, timeout=10)
            soup = BeautifulSoup(response.text, "html.parser")
            headlines = soup.find_all('span', class_='teaser__headline')[:5]
            
            if headlines:
                self.engine.talk("Hier sind die Top-Schlagzeilen von Tagesschau:")
                for i, headline in enumerate(headlines, 1):
                    text = headline.get_text(strip=True)
                    self.engine.notify(f"News {i}", text)
                    self.engine.talk(f"{i}. {text}")
                    time.sleep(0.5)
            else:
                self.engine.talk("Konnte keine Nachrichten laden")
        except Exception as e:
            self.engine.talk(f"Fehler beim Laden der Nachrichten: {e}")
    
    # --- Entertainment ---
    
    def tell_joke(self):
        """Erzählt einen Witz"""
        try:
            joke = pyjokes.get_joke(language='de')
        except:
            joke = pyjokes.get_joke(language='en')
        self.engine.talk(joke)
    
    def flip_coin(self):
        """Wirft eine Münze"""
        result = random.choice(["Kopf", "Zahl"])
        self.engine.talk(f"Die Münze zeigt: {result}")
    
    def roll_dice(self, sides: int = 6):
        """Würfelt"""
        result = random.randint(1, sides)
        self.engine.talk(f"Der Würfel zeigt: {result}")
    
    # --- Calculator ---
    
    def calculate(self, expression: str):
        """Berechnet mathematische Ausdrücke"""
        try:
            # Ersetze Wörter durch Operatoren
            expression = expression.replace("plus", "+")
            expression = expression.replace("minus", "-")
            expression = expression.replace("mal", "*")
            expression = expression.replace("geteilt durch", "/")
            expression = expression.replace("hoch", "**")
            
            # Sichere Auswertung
            allowed_chars = set("0123456789+-*/.() ")
            if all(c in allowed_chars for c in expression):
                result = eval(expression)
                self.engine.talk(f"Das Ergebnis ist {result}")
            else:
                self.engine.talk("Ungültiger Ausdruck")
        except Exception as e:
            self.engine.talk(f"Konnte nicht berechnen: {e}")
    
    # --- Reminders ---
    
    def add_reminder(self, text: str):
        """Fügt eine Erinnerung hinzu"""
        self.engine.reminders.append({
            "text": text,
            "time": datetime.datetime.now()
        })
        self.engine.talk(f"Erinnerung notiert: {text}")
    
    def get_reminders(self):
        """Listet alle Erinnerungen"""
        if self.engine.reminders:
            self.engine.talk(f"Du hast {len(self.engine.reminders)} Erinnerungen:")
            for i, reminder in enumerate(self.engine.reminders, 1):
                self.engine.talk(f"{i}. {reminder['text']}")
        else:
            self.engine.talk("Du hast keine Erinnerungen")
    
    # --- Applications ---
    
    def open_app(self, app_name: str):
        """Öffnet eine Anwendung"""
        apps = {
            "chrome": "chrome",
            "firefox": "firefox",
            "notepad": "notepad",
            "calculator": "calc",
            "explorer": "explorer",
            "terminal": "cmd",
            "word": "winword",
            "excel": "excel",
            "powerpoint": "powerpnt",
        }
        
        app_lower = app_name.lower()
        if app_lower in apps:
            try:
                subprocess.Popen(apps[app_lower])
                self.engine.talk(f"Öffne {app_name}")
            except Exception as e:
                self.engine.talk(f"Konnte {app_name} nicht öffnen: {e}")
        else:
            try:
                subprocess.Popen(app_name)
                self.engine.talk(f"Öffne {app_name}")
            except:
                self.engine.talk(f"Anwendung {app_name} nicht gefunden")
    
    # --- Weather (erfordert API Key) ---
    
    def get_weather(self, city: str = "Berlin"):
        """Holt Wetterdaten"""
        # Hier könntest du OpenWeatherMap API einbinden
        # Für jetzt zeigen wir nur eine Nachricht
        self.engine.talk(f"Wetterfunktion benötigt API Key. Suche stattdessen...")
        self.search_google(f"Wetter {city}")


# =============================================================================
# CHROME AUTOMATION
# =============================================================================

class ChromeAutomation:
    """Chrome Browser Steuerung"""
    
    def __init__(self, engine: UltronEngine):
        self.engine = engine
    
    def execute(self, command: str):
        """Führt Chrome-Befehle aus"""
        if not KEYBOARD_AVAILABLE:
            self.engine.talk("Keyboard-Steuerung nicht verfügbar")
            return
        
        if 'neuer tab' in command or 'new tab' in command:
            press_and_release('ctrl+t')
            self.engine.talk("Neuer Tab geöffnet")
        
        elif 'tab schließen' in command or 'close tab' in command:
            press_and_release('ctrl+w')
            self.engine.talk("Tab geschlossen")
        
        elif 'neues fenster' in command or 'new window' in command:
            press_and_release('ctrl+n')
            self.engine.talk("Neues Fenster geöffnet")
        
        elif 'inkognito' in command or 'incognito' in command:
            press_and_release('ctrl+shift+n')
            self.engine.talk("Inkognito-Fenster geöffnet")
        
        elif 'verlauf' in command or 'history' in command:
            press_and_release('ctrl+h')
            self.engine.talk("Verlauf geöffnet")
        
        elif 'downloads' in command:
            press_and_release('ctrl+j')
            self.engine.talk("Downloads geöffnet")
        
        elif 'lesezeichen' in command or 'bookmark' in command:
            press_and_release('ctrl+d')
            self.engine.talk("Lesezeichen hinzugefügt")


# =============================================================================
# YOUTUBE AUTOMATION
# =============================================================================

class YouTubeAutomation:
    """YouTube Steuerung"""
    
    def __init__(self, engine: UltronEngine):
        self.engine = engine
    
    def execute(self, command: str):
        """Führt YouTube-Befehle aus"""
        if not KEYBOARD_AVAILABLE:
            self.engine.talk("Keyboard-Steuerung nicht verfügbar")
            return
        
        if 'pause' in command or 'stopp' in command:
            press('space')
            self.engine.talk("Pausiert")
        
        elif 'play' in command or 'weiter' in command or 'fortsetzen' in command:
            press('space')
            self.engine.talk("Fortgesetzt")
        
        elif 'vollbild' in command or 'fullscreen' in command:
            press('f')
            self.engine.talk("Vollbild umgeschaltet")
        
        elif 'vorspulen' in command or 'skip' in command:
            press('l')
            self.engine.talk("10 Sekunden vorgesprungen")
        
        elif 'zurückspulen' in command or 'back' in command:
            press('j')
            self.engine.talk("10 Sekunden zurück")
        
        elif 'nächstes' in command or 'next' in command:
            press_and_release('shift+n')
            self.engine.talk("Nächstes Video")
        
        elif 'vorheriges' in command or 'previous' in command:
            press_and_release('shift+p')
            self.engine.talk("Vorheriges Video")
        
        elif 'stumm' in command or 'mute' in command:
            press('m')
            self.engine.talk("Stummschaltung umgeschaltet")


# =============================================================================
# MAIN ULTRON CLASS
# =============================================================================

class ULTRON:
    """Haupt-ULTRON Klasse"""
    
    def __init__(self, config: UltronConfig = None):
        self.config = config or UltronConfig()
        self.engine = UltronEngine(self.config)
        self.features = UltronFeatures(self.engine)
        self.chrome = ChromeAutomation(self.engine)
        self.youtube = YouTubeAutomation(self.engine)
        self.running = False
    
    def greet(self):
        """Begrüßung basierend auf Tageszeit"""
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
        self.engine.talk(f"{greeting}! Ich bin {self.config.ASSISTANT_NAME}. Wie kann ich dir helfen?")
        self.features.get_time()
    
    def process_command(self, command: str):
        """Verarbeitet einen Sprachbefehl"""
        
        if not command:
            return True
        
        # === BEENDEN ===
        if any(word in command for word in ['beenden', 'tschüss', 'auf wiedersehen', 'exit', 'quit', 'schlaf']):
            self.engine.talk("Auf Wiedersehen! Bis zum nächsten Mal.")
            return False
        
        # === ZEIT & DATUM ===
        elif any(word in command for word in ['uhrzeit', 'wie spät', 'zeit']):
            self.features.get_time()
        
        elif any(word in command for word in ['datum', 'welcher tag', 'welches datum']):
            self.features.get_date()
        
        # === SYSTEM ===
        elif any(word in command for word in ['akku', 'batterie', 'battery']):
            self.features.get_battery()
        
        elif 'helligkeit' in command or 'brightness' in command:
            # Extrahiere Zahl
            numbers = re.findall(r'\d+', command)
            if numbers:
                self.features.set_brightness(int(numbers[0]))
            else:
                self.engine.talk("Auf welchen Wert soll ich die Helligkeit setzen?")
        
        # === WEB ===
        elif command.startswith('suche') or command.startswith('google'):
            query = command.replace('suche', '').replace('google', '').strip()
            self.features.search_google(query)
        
        elif command.startswith('wikipedia'):
            query = command.replace('wikipedia', '').strip()
            self.features.search_wikipedia(query)
        
        elif any(word in command for word in ['spiel', 'play', 'youtube']):
            query = command.replace('spiel', '').replace('play', '').replace('auf youtube', '').replace('youtube', '').strip()
            if query:
                self.features.play_youtube(query)
        
        elif command.startswith('öffne') or command.startswith('open'):
            target = command.replace('öffne', '').replace('open', '').strip()
            if any(site in target for site in ['youtube', 'google', 'instagram', 'twitter', 'facebook', 'github', 'netflix', 'amazon']):
                self.features.open_website(target)
            else:
                self.features.open_app(target)
        
        # === NEWS ===
        elif any(word in command for word in ['nachrichten', 'news', 'schlagzeilen']):
            self.features.get_news()
        
        # === ENTERTAINMENT ===
        elif any(word in command for word in ['witz', 'joke']):
            self.features.tell_joke()
        
        elif any(word in command for word in ['münze', 'coin']):
            self.features.flip_coin()
        
        elif any(word in command for word in ['würfel', 'dice']):
            self.features.roll_dice()
        
        # === CALCULATOR ===
        elif any(word in command for word in ['rechne', 'berechne', 'calculate']):
            expression = command.replace('rechne', '').replace('berechne', '').replace('calculate', '').strip()
            self.features.calculate(expression)
        
        # === REMINDERS ===
        elif any(word in command for word in ['erinner', 'remind']):
            if 'mich' in command or 'liste' in command:
                self.features.get_reminders()
            else:
                text = command.replace('erinner mich an', '').replace('erinnere mich an', '').replace('remind me', '').strip()
                if text:
                    self.features.add_reminder(text)
        
        # === CHROME ===
        elif 'chrome' in command or 'browser' in command:
            self.chrome.execute(command)
        
        # === YOUTUBE CONTROLS ===
        elif any(word in command for word in ['pause', 'stopp', 'vollbild', 'vorspulen', 'zurückspulen', 'nächstes video', 'vorheriges video']):
            self.youtube.execute(command)
        
        # === WETTER ===
        elif any(word in command for word in ['wetter', 'weather']):
            city = command.replace('wetter', '').replace('weather', '').replace('in', '').strip()
            self.features.get_weather(city if city else "Berlin")
        
        # === ÜBER ULTRON ===
        elif any(word in command for word in ['wer bist du', 'who are you', 'über dich']):
            self.engine.talk(f"Ich bin {self.config.ASSISTANT_NAME}, dein persönlicher KI-Assistent. "
                           "Ich wurde entwickelt um dir bei alltäglichen Aufgaben zu helfen.")
        
        elif any(word in command for word in ['was kannst du', 'what can you do', 'hilfe', 'help']):
            self.engine.talk("Ich kann die Uhrzeit sagen, im Internet suchen, YouTube Videos abspielen, "
                           "Nachrichten vorlesen, Witze erzählen, rechnen, Erinnerungen setzen, "
                           "und Programme öffnen. Frag mich einfach!")
        
        # === BEGRÜSSUNG ===
        elif any(word in command for word in ['hallo', 'hi', 'hey']):
            responses = ["Hallo!", "Hi! Wie kann ich helfen?", "Hey! Was gibt's?"]
            self.engine.talk(random.choice(responses))
        
        elif any(word in command for word in ['danke', 'thanks']):
            responses = ["Gerne!", "Kein Problem!", "Immer wieder gerne!"]
            self.engine.talk(random.choice(responses))
        
        # === UNBEKANNT ===
        else:
            self.engine.talk("Das habe ich nicht verstanden. Sage 'Hilfe' für eine Liste der Befehle.")
        
        return True
    
    def run(self):
        """Startet ULTRON"""
        self.running = True
        self.greet()
        
        print("\n" + "="*50)
        print(f"{self.config.ASSISTANT_NAME} ist aktiv!")
        print("Sage einen Befehl oder 'Beenden' zum Schließen")
        print("="*50 + "\n")
        
        while self.running:
            command = self.engine.listen()
            
            if self.config.USE_WAKE_WORD and self.config.WAKE_WORD not in command:
                continue
            
            command = command.replace(self.config.WAKE_WORD, '').strip()
            
            if not self.process_command(command):
                self.running = False
                break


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
    
    Starting ULTRON AI Assistant...
    """)
    
    ultron = ULTRON()
    
    try:
        ultron.run()
    except KeyboardInterrupt:
        print("\n\nULTRON beendet.")
    except Exception as e:
        print(f"\nFehler: {e}")
        raise
