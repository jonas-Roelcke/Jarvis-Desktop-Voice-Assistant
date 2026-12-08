#!/usr/bin/env python3
"""
ULTRON Setup Script
Automatische Installation und Konfiguration
"""

import subprocess
import sys
import os
import platform

def check_python_version():
    """Überprüft Python-Version"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8+ erforderlich!")
        print(f"   Aktuelle Version: {version.major}.{version.minor}")
        return False
    print(f"✅ Python {version.major}.{version.minor} OK")
    return True

def install_dependencies():
    """Installiert alle Dependencies"""
    print("\n📦 Installiere Dependencies...")
    
    # Upgrade pip
    subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "pip"])
    
    # Core dependencies
    core_deps = [
        "pyttsx3",
        "SpeechRecognition",
        "psutil",
        "pyjokes",
        "wikipedia",
        "requests",
        "beautifulsoup4",
    ]
    
    # Optional dependencies
    optional_deps = [
        "screen-brightness-control",
        "pywhatkit",
        "pynotifier",
        "pygame",
        "keyboard",
        "pyautogui",
    ]
    
    # Install core
    print("\n🔵 Installiere Kern-Abhängigkeiten...")
    for dep in core_deps:
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", dep])
            print(f"   ✅ {dep}")
        except subprocess.CalledProcessError:
            print(f"   ❌ {dep} - Installation fehlgeschlagen")
            return False
    
    # Install optional
    print("\n🔵 Installiere optionale Abhängigkeiten...")
    for dep in optional_deps:
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", dep])
            print(f"   ✅ {dep}")
        except subprocess.CalledProcessError:
            print(f"   ⚠️ {dep} - Konnte nicht installiert werden (nicht kritisch)")
    
    return True

def check_microphone():
    """Überprüft Mikrofon"""
    print("\n🎤 Überprüfe Mikrofon...")
    try:
        import speech_recognition as sr
        mics = sr.Microphone.list_microphone_names()
        if mics:
            print(f"   ✅ {len(mics)} Mikrofon(e) gefunden:")
            for i, mic in enumerate(mics[:3]):  # Zeige nur erste 3
                print(f"      {i}: {mic}")
            return True
        else:
            print("   ❌ Kein Mikrofon gefunden!")
            return False
    except Exception as e:
        print(f"   ⚠️ Mikrofon-Check fehlgeschlagen: {e}")
        return False

def check_speakers():
    """Überprüft Sprachausgabe"""
    print("\n🔊 Überprüfe Sprachausgabe...")
    try:
        import pyttsx3
        engine = pyttsx3.init()
        voices = engine.getProperty('voices')
        print(f"   ✅ {len(voices)} Stimme(n) verfügbar:")
        for voice in voices[:3]:
            print(f"      - {voice.name}")
        return True
    except Exception as e:
        print(f"   ⚠️ Sprachausgabe-Check fehlgeschlagen: {e}")
        return False

def create_sounds_folder():
    """Erstellt sounds Ordner"""
    print("\n📁 Erstelle Verzeichnisse...")
    sounds_path = os.path.join(os.path.dirname(__file__), "sounds")
    if not os.path.exists(sounds_path):
        os.makedirs(sounds_path)
        print(f"   ✅ Sounds-Ordner erstellt: {sounds_path}")
    else:
        print(f"   ✅ Sounds-Ordner existiert bereits")
    return True

def run_test():
    """Führt einen kurzen Test durch"""
    print("\n🧪 Teste ULTRON...")
    try:
        import pyttsx3
        engine = pyttsx3.init()
        engine.say("ULTRON Installation erfolgreich!")
        engine.runAndWait()
        print("   ✅ Sprachausgabe funktioniert!")
        return True
    except Exception as e:
        print(f"   ⚠️ Test fehlgeschlagen: {e}")
        return False

def main():
    print("""
    ██╗   ██╗██╗  ████████╗██████╗  ██████╗ ███╗   ██╗
    ██║   ██║██║  ╚══██╔══╝██╔══██╗██╔═══██╗████╗  ██║
    ██║   ██║██║     ██║   ██████╔╝██║   ██║██╔██╗ ██║
    ██║   ██║██║     ██║   ██╔══██╗██║   ██║██║╚██╗██║
    ╚██████╔╝███████╗██║   ██║  ██║╚██████╔╝██║ ╚████║
     ╚═════╝ ╚══════╝╚═╝   ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═══╝
    
    🚀 ULTRON Setup Wizard
    """)
    
    print(f"System: {platform.system()} {platform.release()}")
    print(f"Python: {platform.python_version()}")
    print("=" * 50)
    
    # Checks
    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", install_dependencies),
        ("Verzeichnisse", create_sounds_folder),
        ("Mikrofon", check_microphone),
        ("Sprachausgabe", check_speakers),
        ("Test", run_test),
    ]
    
    results = []
    for name, check in checks:
        try:
            result = check()
            results.append((name, result))
        except Exception as e:
            print(f"   ❌ {name} Fehler: {e}")
            results.append((name, False))
    
    # Summary
    print("\n" + "=" * 50)
    print("📋 ZUSAMMENFASSUNG")
    print("=" * 50)
    
    all_ok = True
    for name, result in results:
        status = "✅" if result else "⚠️"
        print(f"   {status} {name}")
        if not result:
            all_ok = False
    
    print("\n" + "=" * 50)
    
    if all_ok:
        print("🎉 ULTRON ist bereit!")
        print("\nStarte mit: python ultron.py")
    else:
        print("⚠️ Einige Checks fehlgeschlagen.")
        print("ULTRON sollte trotzdem funktionieren,")
        print("aber möglicherweise mit eingeschränkten Features.")
        print("\nVersuche: python ultron.py")

if __name__ == "__main__":
    main()
