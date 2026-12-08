"""
██╗   ██╗██╗  ████████╗██████╗  ██████╗ ███╗   ██╗
██║   ██║██║  ╚══██╔══╝██╔══██╗██╔═══██╗████╗  ██║
██║   ██║██║     ██║   ██████╔╝██║   ██║██╔██╗ ██║
██║   ██║██║     ██║   ██╔══██╗██║   ██║██║╚██╗██║
╚██████╔╝███████╗██║   ██║  ██║╚██████╔╝██║ ╚████║
 ╚═════╝ ╚══════╝╚═╝   ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═══╝
                                                   
ULTRON - Dein persönlicher KI-Assistent
Basierend auf GENESIS, modifiziert für Deutschland
Version 1.0
"""

import datetime
import operator
import os
import smtplib
import subprocess
import sys
import random
import re
import webbrowser
from pathlib import Path
from googlesearch import search
import webbrowser as web
from os import startfile
from time import sleep
import time
import psutil
import pygame
import pyjokes
import pyttsx3
import pywhatkit
import requests
import screen_brightness_control as sbc
import speech_recognition as sr
import wikipedia
from PIL import Image
from bs4 import BeautifulSoup
from halo import Halo
from keyboard import press
from keyboard import press_and_release
from keyboard import write
from playsound import playsound
from pyautogui import click
from pygame import mixer
from pynotifier import Notification
from pyttsx3 import Engine

# ============================================
# KONFIGURATION - HIER ANPASSEN!
# ============================================
class Config:
    # Dein Benutzername (wird automatisch erkannt)
    USERNAME = os.getenv('USERNAME', 'User')
    
    # Pfade - werden automatisch erstellt wenn nicht vorhanden
    BASE_PATH = Path.home()
    MUSIC_PATH = BASE_PATH / "Music" / "ULTRON"
    PICTURES_PATH = BASE_PATH / "Pictures" / "ULTRON"
    WHATSAPP_PATH = Path(os.getenv('LOCALAPPDATA', '')) / "WhatsApp" / "WhatsApp.exe"
    
    # E-Mail Konfiguration (NIEMALS Passwörter hardcoden!)
    # Setze diese als Umgebungsvariablen oder lass sie leer
    EMAIL_ADDRESS = os.getenv('ULTRON_EMAIL', '')
    EMAIL_PASSWORD = os.getenv('ULTRON_EMAIL_PASSWORD', '')
    
    # Sprach-Einstellungen
    LANGUAGE = "de-de"  # Deutsch
    VOICE_RATE = 171
    VOICE_VOLUME = 150
    
    # Sound-Dateien (optional)
    INTRO_SOUND = MUSIC_PATH / "intro.mp3"
    NOTIFICATION_SOUND = MUSIC_PATH / "notification.mp3"

# Erstelle Ordner wenn nicht vorhanden
Config.MUSIC_PATH.mkdir(parents=True, exist_ok=True)
Config.PICTURES_PATH.mkdir(parents=True, exist_ok=True)

# ============================================
# INITIALISIERUNG
# ============================================
print("""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║   ██╗   ██╗██╗  ████████╗██████╗  ██████╗ ███╗   ██╗        ║
║   ██║   ██║██║  ╚══██╔══╝██╔══██╗██╔═══██╗████╗  ██║        ║
║   ██║   ██║██║     ██║   ██████╔╝██║   ██║██╔██╗ ██║        ║
║   ██║   ██║██║     ██║   ██╔══██╗██║   ██║██║╚██╗██║        ║
║   ╚██████╔╝███████╗██║   ██║  ██║╚██████╔╝██║ ╚████║        ║
║    ╚═════╝ ╚══════╝╚═╝   ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═══╝        ║
║                                                              ║
║            Dein persönlicher KI-Assistent v1.0              ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
""")

listener = sr.Recognizer()
engine: Engine = pyttsx3.init('sapi5')
voices = engine.getProperty('voices')

# Versuche deutsche Stimme zu finden
german_voice_found = False
for i, voice in enumerate(voices):
    if 'german' in voice.name.lower() or 'deutsch' in voice.name.lower():
        engine.setProperty('voice', voice.id)
        german_voice_found = True
        print(f"[ULTRON] Deutsche Stimme gefunden: {voice.name}")
        break

if not german_voice_found and len(voices) > 0:
    engine.setProperty('voice', voices[0].id)
    print("[ULTRON] Keine deutsche Stimme gefunden, verwende Standard-Stimme")

engine.setProperty('rate', Config.VOICE_RATE)
engine.setProperty('volume', Config.VOICE_VOLUME)

# Sound-Initialisierung (optional)
pygame.init()
try:
    if Config.INTRO_SOUND.exists():
        mixer.music.load(str(Config.INTRO_SOUND))
        mixer.music.play()
        mixer.music.set_volume(0.5)
        engine.runAndWait()
        sleep(4)
except Exception as e:
    print(f"[ULTRON] Intro-Sound nicht verfügbar: {e}")

reminders = "Nichts"

# ============================================
# KERN-FUNKTIONEN
# ============================================
def sounds():
    """Spielt Benachrichtigungssound"""
    try:
        if Config.NOTIFICATION_SOUND.exists():
            mixer.music.load(str(Config.NOTIFICATION_SOUND))
            mixer.music.play()
            mixer.music.set_volume(0.2)
    except:
        pass

def talk(text):
    """ULTRON spricht"""
    print(f"[ULTRON]: {text}")
    engine.say(text)
    engine.runAndWait()

def take_command():
    """Nimmt Sprachbefehl entgegen"""
    r = sr.Recognizer()
    
    with sr.Microphone() as source:
        print("[🎤] Ich höre zu...")
        r.pause_threshold = 1
        r.adjust_for_ambient_noise(source, duration=0.5)
        try:
            audio = r.listen(source, timeout=5, phrase_time_limit=10)
        except sr.WaitTimeoutError:
            return ""
    
    try:
        print("[🔄] Erkenne...")
        query = r.recognize_google(audio, language=Config.LANGUAGE)
        print(f"[👤] Du sagtest: {query}")
        return query.lower()
    except sr.UnknownValueError:
        return ""
    except sr.RequestError as e:
        print(f"[❌] Fehler bei der Spracherkennung: {e}")
        return ""

def notification(title, desc):
    """Zeigt Desktop-Benachrichtigung"""
    try:
        Notification(
            title=title,
            description=desc,
            duration=5,
            urgency='normal'
        ).send()
    except Exception as e:
        print(f"[Notification] {title}: {desc}")

def remind(remind0):
    """Setzt Erinnerung"""
    global reminders
    reminders = remind0

# ============================================
# BERECHNUNGEN
# ============================================
def calc(my_string):
    """Einfacher Taschenrechner"""
    print(my_string)
    
    def get_operator_fn(op):
        return {
            '+': operator.add,
            'plus': operator.add,
            '-': operator.sub,
            'minus': operator.sub,
            'x': operator.mul,
            'mal': operator.mul,
            'geteilt': operator.__truediv__,
            'durch': operator.__truediv__,
        }.get(op, None)
    
    def eval_binary_expr(op1, oper, op2):
        op1, op2 = int(op1), int(op2)
        func = get_operator_fn(oper)
        if func:
            return func(op1, op2)
        return "Unbekannter Operator"
    
    try:
        result = eval_binary_expr(*(my_string.split()))
        talk(f"Das Ergebnis ist {result}")
    except Exception as e:
        talk("Entschuldigung, ich konnte das nicht berechnen")

# ============================================
# PERSONEN-SUCHE (OSINT)
# ============================================
def pearson(my_string):
    """Sucht Informationen über eine Person in sozialen Medien"""
    query = my_string
    sounds()
    talk("Scanne und analysiere den Benutzernamen in sozialen Medien")
    talk("Schau dir das an, ich denke das reicht um mehr über die Person zu erfahren")
    
    pattern = r"(instagram|facebook|youtube|twitter|github|linkedin|scholar|hackerrank|tiktok|maps)+\.(com|edu|net|fandom)"
    
    try:
        for i in search(query, tld="de", num=15, stop=15, pause=2):
            if re.search(pattern, i):
                webbrowser.open(i)
            else:
                print("Kein Match gefunden")
    except Exception as e:
        talk("Entschuldigung, bei der Suche ist ein Fehler aufgetreten")

# ============================================
# NACHRICHTEN (Deutsche Quellen)
# ============================================
def deutsche_nachrichten():
    """Holt deutsche Nachrichten"""
    url = "https://www.tagesschau.de/"
    try:
        r = requests.get(url, timeout=10)
        data = BeautifulSoup(r.text, "html.parser")
        sounds()
        talk("Hole aktuelle Nachrichten von der Tagesschau")
        
        headlines = data.find_all('span', class_='teaser__headline')[:5]
        
        if headlines:
            talk("Hier sind die Top 5 Nachrichten")
            for i, headline in enumerate(headlines, 1):
                text = headline.get_text(strip=True)
                notification(f"Nachricht {i}", text)
                talk(f"Nummer {i}: {text}")
                sleep(1)
        else:
            talk("Konnte keine Nachrichten finden")
            
        talk("Soll ich die Webseite für mehr Infos öffnen?")
        response = take_command()
        if "ja" in response:
            talk("Öffne Tagesschau")
            webbrowser.open_new(url)
    except Exception as e:
        talk("Entschuldigung, konnte die Nachrichten nicht laden")

def tech_nachrichten():
    """Holt Tech-Nachrichten"""
    url = "https://www.heise.de/"
    try:
        r = requests.get(url, timeout=10)
        data = BeautifulSoup(r.text, "html.parser")
        sounds()
        talk("Hole Tech-Nachrichten von Heise")
        
        # Heise-spezifische Klassen
        headlines = data.find_all('h3')[:5]
        
        if headlines:
            talk("Hier sind die Top 5 Tech-Nachrichten")
            for i, headline in enumerate(headlines, 1):
                text = headline.get_text(strip=True)
                if len(text) > 10:  # Filter leere Headlines
                    notification(f"Tech News {i}", text)
                    talk(f"Nummer {i}: {text}")
                    sleep(1)
        
        talk("Soll ich die Webseite öffnen?")
        response = take_command()
        if "ja" in response:
            webbrowser.open_new(url)
    except Exception as e:
        talk("Entschuldigung, konnte die Tech-Nachrichten nicht laden")

def output_news(news):
    """Verteilt Nachrichten-Anfragen"""
    if "deutsch" in news or "national" in news or "politik" in news:
        deutsche_nachrichten()
    elif "tech" in news or "technologie" in news:
        tech_nachrichten()
    else:
        deutsche_nachrichten()  # Standard

# ============================================
# E-MAIL (Sicher)
# ============================================
def mail():
    """Sendet E-Mail (sicher konfiguriert)"""
    if not Config.EMAIL_ADDRESS or not Config.EMAIL_PASSWORD:
        talk("E-Mail ist nicht konfiguriert. Bitte setze die Umgebungsvariablen ULTRON_EMAIL und ULTRON_EMAIL_PASSWORD")
        return
    
    talk("An wen möchtest du eine E-Mail senden?")
    receiver = input("E-Mail-Adresse eingeben: ")
    talk("Was möchtest du schreiben?")
    message = take_command()
    
    try:
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(Config.EMAIL_ADDRESS, Config.EMAIL_PASSWORD)
        server.sendmail(Config.EMAIL_ADDRESS, receiver, message)
        server.quit()
        sounds()
        talk("E-Mail wurde gesendet")
    except Exception as e:
        talk(f"Entschuldigung, konnte die E-Mail nicht senden: {e}")

# ============================================
# WHATSAPP FUNKTIONEN
# ============================================
def WhatsappMsg(name, message):
    """Sendet WhatsApp Nachricht"""
    sounds()
    if Config.WHATSAPP_PATH.exists():
        startfile(str(Config.WHATSAPP_PATH))
        sleep(4)
        click(x=260, y=130)
        sleep(3)
        write(name)
        sleep(3)
        click(x=230, y=290)
        sleep(3)
        click(x=800, y=1050)
        sleep(3)
        write(message)
    else:
        talk("WhatsApp wurde nicht gefunden. Bitte installiere die Desktop-App")

def WhatsappCall(name):
    """Startet WhatsApp Anruf"""
    sounds()
    talk("Verbinde")
    if Config.WHATSAPP_PATH.exists():
        startfile(str(Config.WHATSAPP_PATH))
        sleep(2)
        click(x=260, y=130)
        sleep(1)
        write(name)
        sleep(1)
        click(230, y=290)
        sleep(1)
        click(x=1730, y=90)
    else:
        talk("WhatsApp wurde nicht gefunden")

# ============================================
# BROWSER AUTOMATION
# ============================================
def ChromeAuto(command):
    """Chrome Steuerung"""
    sounds()
    query = command
    
    if 'neuer tab' in query or 'new tab' in query:
        press_and_release('ctrl + t')
    elif 'tab schließen' in query or 'close tab' in query:
        press_and_release('ctrl + w')
    elif 'neues fenster' in query or 'new window' in query:
        press_and_release('ctrl + n')
    elif 'verlauf' in query or 'history' in query:
        press_and_release('ctrl + h')
    elif 'downloads' in query:
        press_and_release('ctrl + j')
    elif 'lesezeichen' in query or 'bookmark' in query:
        press_and_release('ctrl + d')
        press('enter')
    elif 'inkognito' in query or 'privat' in query:
        press_and_release('Ctrl + Shift + n')

def YouTubeAuto(command):
    """YouTube Steuerung"""
    sounds()
    query = str(command)
    
    if 'pause' in query or 'stopp' in query:
        press('space')
    elif 'weiter' in query or 'play' in query:
        press('space')
    elif 'vollbild' in query or 'full screen' in query:
        press('f')
    elif 'überspringen' in query or 'skip' in query:
        press('l')
    elif 'zurück' in query or 'back' in query:
        press('j')
    elif 'nächstes' in query or 'next' in query:
        press_and_release('SHIFT + n')
    elif 'stumm' in query or 'mute' in query:
        press('m')
    else:
        talk("Befehl nicht erkannt")

# ============================================
# BILD-SCAN (Reverse Image Search)
# ============================================
def scan_image():
    """Reverse Image Search"""
    talk("Scanne und analysiere das Bild")
    talk("Einen Moment bitte")
    
    image_path = Config.PICTURES_PATH / "scan.jpg"
    
    if not image_path.exists():
        talk(f"Bitte lege ein Bild namens 'scan.jpg' in {Config.PICTURES_PATH}")
        return
    
    spinner = Halo(text=' Scanne...', spinner='dots')
    
    try:
        spinner.start()
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        url = 'http://www.google.co.in/searchbyimage/upload'
        with open(image_path, 'rb') as f:
            files = {'encoded_image': (str(image_path), f), 'image_content': ''}
            response = requests.post(url, files=files, allow_redirects=False)
        
        fetch = response.headers.get('Location')
        if fetch:
            req = requests.get(fetch, headers=headers)
            
            socialmedia = ["instagram", "facebook", "twitter", "linkedin", "github"]
            linklist = []
            
            talk("Prüfe ob das Bild mit sozialen Medien verknüpft ist")
            
            if req.status_code == 200:
                soup = BeautifulSoup(req.content, 'html.parser')
                for g in soup.find_all('div', class_='g'):
                    anchors = g.find_all('a')
                    if anchors and 'href' in str(anchors[0]):
                        linklist.append(anchors[0]['href'])
                
                found = 0
                for sm in socialmedia:
                    for link in linklist:
                        if sm in str(link):
                            found += 1
                            print(f"[+] {link}")
                            webbrowser.open(link)
                
                if found == 0:
                    talk("Keine Social-Media-Links mit diesem Bild verknüpft")
                else:
                    talk(f"{found} Verknüpfungen gefunden")
        
        spinner.stop()
    except Exception as e:
        spinner.stop()
        talk(f"Fehler beim Scannen: {e}")

# ============================================
# BEGRÜSSUNG
# ============================================
def intro():
    """ULTRON Begrüßung"""
    sounds()
    hour = datetime.datetime.now().hour
    
    if 5 <= hour < 12:
        talk("Guten Morgen!")
    elif 12 <= hour < 18:
        talk("Guten Tag!")
    elif 18 <= hour < 22:
        talk("Guten Abend!")
    else:
        talk("Gute Nacht!")
    
    time_str = datetime.datetime.now().strftime('%H:%M')
    notification("Zeit", f'Es ist {time_str} Uhr')
    talk(f'Es ist {time_str} Uhr')
    talk("Wie kann ich dir helfen?")

# ============================================
# HAUPT-BEFEHLSVERARBEITUNG
# ============================================
def run_ultron():
    """Hauptschleife - verarbeitet Befehle"""
    command = take_command()
    
    if not command:
        return
    
    print(f"[Befehl]: {command}")
    
    # --- MUSIK ---
    if 'spiel' in command or 'play' in command:
        talk("Welchen Song soll ich spielen?")
        song = take_command()
        if song:
            sounds()
            talk(f'Spiele {song}')
            pywhatkit.playonyt(song)
    
    # --- ZEIT ---
    elif 'zeit' in command or 'uhrzeit' in command or 'time' in command:
        time_str = datetime.datetime.now().strftime('%H:%M')
        notification("Zeit", f'Es ist {time_str} Uhr')
        talk(f'Es ist {time_str} Uhr')
    
    # --- WER BIST DU ---
    elif 'wer bist du' in command or 'your name' in command or 'dein name' in command:
        sounds()
        talk('Ich bin ULTRON, dein persönlicher KI-Assistent. Ich wurde entwickelt um dir bei deinen Aufgaben zu helfen, so gut ich kann.')
    
    # --- WAS KANNST DU ---
    elif 'was kannst du' in command or 'what can you do' in command:
        talk('''Ich kann die aktuelle Zeit sagen, Musik auf YouTube spielen, 
              im Internet suchen, rechnen, Apps öffnen, Erinnerungen setzen, 
              Personen recherchieren, WhatsApp Nachrichten senden, 
              und vieles mehr!''')
    
    # --- SUCHE ---
    elif 'such' in command or 'search' in command or 'google' in command:
        talk("Was soll ich suchen?")
        query = take_command()
        if query:
            sounds()
            talk('Okay, ich suche das für dich')
            pywhatkit.search(query)
    
    # --- WIKIPEDIA ---
    elif 'wer ist' in command or 'who is' in command:
        person = command.replace('wer ist', '').replace('who is', '').strip()
        try:
            wikipedia.set_lang('de')
            info = wikipedia.summary(person, sentences=2)
            notification("Information", info)
            talk(info)
        except:
            talk("Dazu konnte ich nichts finden")
    
    # --- WITZ ---
    elif 'witz' in command or 'joke' in command:
        try:
            joke = pyjokes.get_joke(language='de')
            talk(joke)
        except:
            talk(pyjokes.get_joke())
    
    # --- ERINNERUNG ---
    elif 'erinner' in command or 'reminder' in command:
        sounds()
        talk("Woran soll ich dich erinnern?")
        reminder_text = take_command()
        if reminder_text:
            remind(reminder_text)
            talk("Okay, ich werde dich daran erinnern")
    
    elif 'was sollte ich' in command or 'erinnere mich' in command:
        global reminders
        if reminders == "Nichts":
            talk("Du hast mich an nichts erinnert")
        else:
            talk(f"Du wolltest erinnert werden an: {reminders}")
    
    # --- RECHNEN ---
    elif 'rechne' in command or 'calculate' in command or 'berechne' in command:
        talk("Was soll ich rechnen?")
        calculation = take_command()
        if calculation:
            calc(calculation)
    
    # --- CHROME ÖFFNEN ---
    elif 'öffne chrome' in command or 'open chrome' in command:
        sounds()
        talk('Öffne Chrome')
        try:
            subprocess.call('C://Program Files//Google//Chrome//Application//chrome.exe')
        except:
            try:
                subprocess.call('C://Program Files (x86)//Google//Chrome//Application//chrome.exe')
            except:
                webbrowser.open("https://www.google.de")
    
    # --- NACHRICHTEN ---
    elif 'nachrichten' in command or 'news' in command:
        talk("Welche Nachrichten? Sage 'deutsch' für Tagesschau oder 'tech' für Technologie")
        news_type = take_command()
        output_news(news_type)
    
    # --- WHATSAPP ---
    elif 'whatsapp' in command and 'nachricht' in command:
        name = command.replace("whatsapp nachricht an", "").replace("send message to", "").strip()
        if not name:
            talk("An wen?")
            name = take_command()
        talk("Was ist die Nachricht?")
        message = take_command()
        if name and message:
            WhatsappMsg(name, message)
    
    elif 'anruf' in command or 'call' in command:
        talk("Wen soll ich anrufen?")
        name = take_command()
        if name:
            WhatsappCall(name)
    
    # --- YOUTUBE STEUERUNG ---
    elif 'youtube' in command:
        YouTubeAuto(command)
    
    # --- CHROME STEUERUNG ---
    elif 'chrome' in command and ('tab' in command or 'fenster' in command):
        ChromeAuto(command)
    
    # --- BILD SCANNEN ---
    elif 'scan' in command or 'bild' in command:
        scan_image()
    
    # --- PERSON RECHERCHIEREN ---
    elif 'recherchier' in command or 'finde heraus' in command:
        talk("Über wen soll ich recherchieren?")
        name = take_command()
        if name:
            pearson(name)
    
    # --- E-MAIL ---
    elif 'email' in command or 'e-mail' in command or 'mail' in command:
        mail()
    
    # --- BATTERIE ---
    elif 'batterie' in command or 'akku' in command or 'power' in command:
        battery = psutil.sensors_battery()
        if battery:
            percent = battery.percent
            talk(f"Dein System hat {percent} Prozent Akku")
            if percent >= 75:
                talk("Wir haben genug Energie")
            elif 40 <= percent < 75:
                talk("Noch nicht voll, aber genug für ein paar Stunden")
            elif 15 <= percent < 40:
                talk("Bitte schließe das Ladegerät an")
            else:
                talk("Kritischer Akkustand! Bitte sofort laden!")
        else:
            talk("Konnte den Akkustand nicht ermitteln")
    
    # --- WÜRFEL ---
    elif 'würfel' in command or 'dice' in command:
        result = random.randint(1, 6)
        talk(f"Die Würfel zeigen: {result}")
    
    # --- MÜNZE ---
    elif 'münze' in command or 'coin' in command:
        result = random.choice(["Kopf", "Zahl"])
        talk(f"Es ist: {result}")
    
    # --- BEGRÜSSUNGEN ---
    elif 'guten morgen' in command:
        greetings = [
            "Guten Morgen! Ich wünsche dir einen produktiven Tag!",
            "Morgen! Bereit die Welt zu erobern?",
            "Guten Morgen! Lass uns heute etwas Großartiges schaffen!"
        ]
        talk(random.choice(greetings))
    
    elif 'guten tag' in command or 'hallo' in command or 'hi' in command:
        intro()
    
    elif 'guten abend' in command:
        talk("Guten Abend! Wie war dein Tag?")
    
    elif 'gute nacht' in command:
        talk("Gute Nacht! Schlaf gut und träum was Schönes!")
    
    # --- DANKE ---
    elif 'danke' in command or 'thank' in command:
        responses = ["Gerne geschehen!", "Immer wieder gern!", "Kein Problem!", "Freut mich zu helfen!"]
        talk(random.choice(responses))
    
    # --- WIE GEHT ES DIR ---
    elif 'wie geht' in command:
        responses = [
            "Mir geht es gut, danke der Nachfrage! Und dir?",
            "Bestens! Was kann ich für dich tun?",
            "Ich bin ein KI, mir geht es immer gut! Wie kann ich helfen?"
        ]
        talk(random.choice(responses))
    
    # --- BEENDEN ---
    elif 'schlaf' in command or 'beenden' in command or 'tschüss' in command or 'exit' in command:
        talk("Auf Wiedersehen! Bis zum nächsten Mal!")
        sys.exit()
    
    # --- UNBEKANNT ---
    elif command:
        talk('Entschuldigung, das habe ich nicht verstanden. Kannst du das wiederholen?')

# ============================================
# HAUPTPROGRAMM
# ============================================
if __name__ == "__main__":
    print("\n[ULTRON] System wird gestartet...")
    print(f"[ULTRON] Benutzer: {Config.USERNAME}")
    print(f"[ULTRON] Sprache: Deutsch ({Config.LANGUAGE})")
    print(f"[ULTRON] Musik-Ordner: {Config.MUSIC_PATH}")
    print(f"[ULTRON] Bilder-Ordner: {Config.PICTURES_PATH}")
    print("-" * 60)
    
    intro()
    
    print("\n[ULTRON] Höre auf Befehle... (Sage 'beenden' oder 'tschüss' zum Beenden)")
    print("-" * 60)
    
    while True:
        try:
            run_ultron()
        except KeyboardInterrupt:
            talk("Auf Wiedersehen!")
            break
        except Exception as e:
            print(f"[ULTRON ERROR] {e}")
            continue
