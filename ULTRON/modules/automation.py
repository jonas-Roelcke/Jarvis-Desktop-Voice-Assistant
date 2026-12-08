"""
ULTRON Automation Module
Erweiterte System- und App-Automatisierung
"""

import os
import subprocess
import time
from typing import Optional

try:
    from keyboard import press, press_and_release, write
    from pyautogui import click, moveTo, screenshot
    AUTOMATION_AVAILABLE = True
except ImportError:
    AUTOMATION_AVAILABLE = False


class SystemAutomation:
    """System-Automatisierung für Windows/Linux/Mac"""
    
    def __init__(self, engine=None):
        self.engine = engine
        self.os_type = os.name  # 'nt' for Windows, 'posix' for Linux/Mac
    
    def _speak(self, text: str):
        if self.engine:
            self.engine.talk(text)
        print(f"[System] {text}")
    
    # === VOLUME CONTROL ===
    
    def set_volume(self, level: int):
        """Setzt Systemlautstärke (0-100)"""
        if self.os_type == 'nt':  # Windows
            try:
                from ctypes import cast, POINTER
                from comtypes import CLSCTX_ALL
                from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
                
                devices = AudioUtilities.GetSpeakers()
                interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
                volume = cast(interface, POINTER(IAudioEndpointVolume))
                volume.SetMasterVolumeLevelScalar(level / 100, None)
                self._speak(f"Lautstärke auf {level}% gesetzt")
            except ImportError:
                self._speak("Pycaw nicht installiert. Versuche Tastenkombination...")
                self._volume_via_keys(level)
        else:
            self._speak("Lautstärkesteuerung nur auf Windows verfügbar")
    
    def _volume_via_keys(self, level: int):
        """Setzt Lautstärke via Tasten (Fallback)"""
        if not AUTOMATION_AVAILABLE:
            return
        
        # Mute und dann schrittweise erhöhen
        press_and_release('volume_mute')
        time.sleep(0.1)
        press_and_release('volume_mute')
        
        steps = level // 2  # ~2% pro Tastendruck
        for _ in range(steps):
            press_and_release('volume_up')
            time.sleep(0.05)
    
    def mute(self):
        """Schaltet stumm"""
        if AUTOMATION_AVAILABLE:
            press_and_release('volume_mute')
            self._speak("Stummgeschaltet")
    
    # === WINDOW MANAGEMENT ===
    
    def minimize_all(self):
        """Minimiert alle Fenster"""
        if AUTOMATION_AVAILABLE:
            press_and_release('win+d')
            self._speak("Alle Fenster minimiert")
    
    def switch_window(self):
        """Wechselt zum nächsten Fenster"""
        if AUTOMATION_AVAILABLE:
            press_and_release('alt+tab')
    
    def close_window(self):
        """Schließt aktuelles Fenster"""
        if AUTOMATION_AVAILABLE:
            press_and_release('alt+F4')
            self._speak("Fenster geschlossen")
    
    def snap_left(self):
        """Fenster links andocken"""
        if AUTOMATION_AVAILABLE:
            press_and_release('win+left')
    
    def snap_right(self):
        """Fenster rechts andocken"""
        if AUTOMATION_AVAILABLE:
            press_and_release('win+right')
    
    def maximize(self):
        """Fenster maximieren"""
        if AUTOMATION_AVAILABLE:
            press_and_release('win+up')
    
    # === SCREENSHOTS ===
    
    def take_screenshot(self, filename: str = None) -> Optional[str]:
        """Macht einen Screenshot"""
        if not AUTOMATION_AVAILABLE:
            self._speak("Screenshot nicht verfügbar")
            return None
        
        try:
            if not filename:
                filename = f"screenshot_{int(time.time())}.png"
            
            img = screenshot()
            img.save(filename)
            self._speak(f"Screenshot gespeichert: {filename}")
            return filename
        except Exception as e:
            self._speak(f"Screenshot fehlgeschlagen: {e}")
            return None
    
    # === POWER MANAGEMENT ===
    
    def shutdown(self, delay: int = 60):
        """Fährt Computer herunter"""
        self._speak(f"Computer wird in {delay} Sekunden heruntergefahren")
        
        if self.os_type == 'nt':
            subprocess.run(['shutdown', '/s', '/t', str(delay)])
        else:
            subprocess.run(['shutdown', '-h', f'+{delay // 60}'])
    
    def restart(self, delay: int = 60):
        """Startet Computer neu"""
        self._speak(f"Computer wird in {delay} Sekunden neu gestartet")
        
        if self.os_type == 'nt':
            subprocess.run(['shutdown', '/r', '/t', str(delay)])
        else:
            subprocess.run(['shutdown', '-r', f'+{delay // 60}'])
    
    def cancel_shutdown(self):
        """Bricht geplantes Herunterfahren ab"""
        if self.os_type == 'nt':
            subprocess.run(['shutdown', '/a'])
        else:
            subprocess.run(['shutdown', '-c'])
        self._speak("Herunterfahren abgebrochen")
    
    def lock_screen(self):
        """Sperrt den Bildschirm"""
        if self.os_type == 'nt':
            subprocess.run(['rundll32.exe', 'user32.dll,LockWorkStation'])
        else:
            subprocess.run(['gnome-screensaver-command', '-l'])
        self._speak("Bildschirm gesperrt")
    
    def sleep(self):
        """Versetzt Computer in Standby"""
        if self.os_type == 'nt':
            subprocess.run(['rundll32.exe', 'powrprof.dll,SetSuspendState', '0', '1', '0'])
        else:
            subprocess.run(['systemctl', 'suspend'])


class AppAutomation:
    """Anwendungs-Automatisierung"""
    
    def __init__(self, engine=None):
        self.engine = engine
        self.os_type = os.name
    
    def _speak(self, text: str):
        if self.engine:
            self.engine.talk(text)
        print(f"[App] {text}")
    
    # === COMMON APPS ===
    
    def open_app(self, app_name: str) -> bool:
        """Öffnet eine Anwendung"""
        
        # Windows-spezifische Apps
        windows_apps = {
            "notepad": "notepad",
            "calculator": "calc",
            "paint": "mspaint",
            "wordpad": "wordpad",
            "explorer": "explorer",
            "cmd": "cmd",
            "powershell": "powershell",
            "task manager": "taskmgr",
            "control panel": "control",
            "settings": "ms-settings:",
            "word": "winword",
            "excel": "excel",
            "powerpoint": "powerpnt",
            "outlook": "outlook",
            "teams": "teams",
            "discord": "discord",
            "spotify": "spotify",
            "steam": "steam",
            "chrome": "chrome",
            "firefox": "firefox",
            "edge": "msedge",
            "code": "code",  # VS Code
            "vscode": "code",
        }
        
        app_lower = app_name.lower()
        
        if app_lower in windows_apps:
            try:
                subprocess.Popen(windows_apps[app_lower], shell=True)
                self._speak(f"Öffne {app_name}")
                return True
            except Exception as e:
                self._speak(f"Konnte {app_name} nicht öffnen: {e}")
                return False
        else:
            # Versuche direkt zu starten
            try:
                subprocess.Popen(app_name, shell=True)
                self._speak(f"Öffne {app_name}")
                return True
            except:
                self._speak(f"App nicht gefunden: {app_name}")
                return False
    
    def close_app(self, app_name: str) -> bool:
        """Schließt eine Anwendung"""
        try:
            if self.os_type == 'nt':
                subprocess.run(['taskkill', '/im', f'{app_name}.exe', '/f'], 
                             capture_output=True)
            else:
                subprocess.run(['pkill', app_name], capture_output=True)
            
            self._speak(f"{app_name} geschlossen")
            return True
        except Exception as e:
            self._speak(f"Konnte {app_name} nicht schließen: {e}")
            return False
    
    # === FILE OPERATIONS ===
    
    def open_file(self, filepath: str) -> bool:
        """Öffnet eine Datei mit Standardprogramm"""
        if os.path.exists(filepath):
            try:
                if self.os_type == 'nt':
                    os.startfile(filepath)
                else:
                    subprocess.run(['xdg-open', filepath])
                self._speak(f"Öffne {os.path.basename(filepath)}")
                return True
            except Exception as e:
                self._speak(f"Fehler beim Öffnen: {e}")
                return False
        else:
            self._speak(f"Datei nicht gefunden: {filepath}")
            return False
    
    def open_folder(self, path: str = None) -> bool:
        """Öffnet einen Ordner im Explorer"""
        if path is None:
            path = os.path.expanduser("~")
        
        if os.path.exists(path):
            try:
                if self.os_type == 'nt':
                    subprocess.Popen(['explorer', path])
                else:
                    subprocess.Popen(['xdg-open', path])
                self._speak(f"Öffne Ordner")
                return True
            except Exception as e:
                self._speak(f"Fehler: {e}")
                return False
        else:
            self._speak(f"Ordner nicht gefunden: {path}")
            return False


class TextAutomation:
    """Text-Eingabe Automatisierung"""
    
    def __init__(self, engine=None):
        self.engine = engine
    
    def _speak(self, text: str):
        if self.engine:
            self.engine.talk(text)
    
    def type_text(self, text: str, interval: float = 0.0):
        """Tippt Text"""
        if not AUTOMATION_AVAILABLE:
            self._speak("Text-Automation nicht verfügbar")
            return
        
        write(text, interval)
        self._speak("Text eingegeben")
    
    def press_key(self, key: str):
        """Drückt eine Taste"""
        if not AUTOMATION_AVAILABLE:
            return
        press(key)
    
    def hotkey(self, *keys):
        """Führt Tastenkombination aus"""
        if not AUTOMATION_AVAILABLE:
            return
        press_and_release('+'.join(keys))
    
    # === COMMON SHORTCUTS ===
    
    def copy(self):
        """Kopieren"""
        if AUTOMATION_AVAILABLE:
            press_and_release('ctrl+c')
    
    def paste(self):
        """Einfügen"""
        if AUTOMATION_AVAILABLE:
            press_and_release('ctrl+v')
    
    def cut(self):
        """Ausschneiden"""
        if AUTOMATION_AVAILABLE:
            press_and_release('ctrl+x')
    
    def undo(self):
        """Rückgängig"""
        if AUTOMATION_AVAILABLE:
            press_and_release('ctrl+z')
    
    def redo(self):
        """Wiederholen"""
        if AUTOMATION_AVAILABLE:
            press_and_release('ctrl+y')
    
    def select_all(self):
        """Alles auswählen"""
        if AUTOMATION_AVAILABLE:
            press_and_release('ctrl+a')
    
    def save(self):
        """Speichern"""
        if AUTOMATION_AVAILABLE:
            press_and_release('ctrl+s')
    
    def find(self):
        """Suchen öffnen"""
        if AUTOMATION_AVAILABLE:
            press_and_release('ctrl+f')


# Standalone Test
if __name__ == "__main__":
    print("🤖 ULTRON Automation Module Test")
    print("=" * 40)
    
    system = SystemAutomation()
    app = AppAutomation()
    
    print("\nSystem Automation: OK")
    print("App Automation: OK")
    
    if AUTOMATION_AVAILABLE:
        print("Keyboard/Mouse Control: Available")
    else:
        print("Keyboard/Mouse Control: Not Available (install keyboard, pyautogui)")
