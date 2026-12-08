# -*- coding: utf-8 -*-
"""
ULTRON System Control
=====================
Vollstaendige Systemsteuerung - Apps, Prozesse, Hardware
"""

import os
import sys
import subprocess
import platform
import shutil
import psutil
from typing import List, Dict, Optional
from datetime import datetime

class SystemController:
    """Systemsteuerung fuer ULTRON"""
    
    def __init__(self):
        self.os_type = platform.system()  # Windows, Linux, Darwin (Mac)
        self.is_windows = self.os_type == "Windows"
        self.is_linux = self.os_type == "Linux"
        self.is_mac = self.os_type == "Darwin"
        
        # Haeufig genutzte Apps (Windows-Pfade)
        self.apps = {
            # Browser
            "chrome": r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            "firefox": r"C:\Program Files\Mozilla Firefox\firefox.exe",
            "edge": r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            "brave": r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe",
            
            # Kommunikation
            "discord": os.path.expandvars(r"%LOCALAPPDATA%\Discord\Update.exe --processStart Discord.exe"),
            "telegram": os.path.expandvars(r"%APPDATA%\Telegram Desktop\Telegram.exe"),
            "slack": os.path.expandvars(r"%LOCALAPPDATA%\slack\slack.exe"),
            "teams": os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Teams\Update.exe --processStart Teams.exe"),
            "zoom": r"C:\Program Files\Zoom\bin\Zoom.exe",
            "skype": r"C:\Program Files\Microsoft\Skype for Desktop\Skype.exe",
            
            # Entwicklung
            "vscode": os.path.expandvars(r"%LOCALAPPDATA%\Programs\Microsoft VS Code\Code.exe"),
            "code": os.path.expandvars(r"%LOCALAPPDATA%\Programs\Microsoft VS Code\Code.exe"),
            "visual studio": r"C:\Program Files\Microsoft Visual Studio\2022\Community\Common7\IDE\devenv.exe",
            "sublime": r"C:\Program Files\Sublime Text\sublime_text.exe",
            "pycharm": os.path.expandvars(r"%LOCALAPPDATA%\JetBrains\PyCharm Community Edition\bin\pycharm64.exe"),
            "intellij": os.path.expandvars(r"%LOCALAPPDATA%\JetBrains\IntelliJ IDEA\bin\idea64.exe"),
            "git bash": r"C:\Program Files\Git\git-bash.exe",
            "terminal": "wt",  # Windows Terminal
            "cmd": "cmd",
            "powershell": "powershell",
            
            # Medien
            "spotify": os.path.expandvars(r"%APPDATA%\Spotify\Spotify.exe"),
            "vlc": r"C:\Program Files\VideoLAN\VLC\vlc.exe",
            "itunes": r"C:\Program Files\iTunes\iTunes.exe",
            
            # Gaming
            "steam": r"C:\Program Files (x86)\Steam\Steam.exe",
            "epic": r"C:\Program Files (x86)\Epic Games\Launcher\Portal\Binaries\Win64\EpicGamesLauncher.exe",
            "origin": r"C:\Program Files (x86)\Origin\Origin.exe",
            "battle.net": r"C:\Program Files (x86)\Battle.net\Battle.net.exe",
            
            # Office
            "word": r"C:\Program Files\Microsoft Office\root\Office16\WINWORD.EXE",
            "excel": r"C:\Program Files\Microsoft Office\root\Office16\EXCEL.EXE",
            "powerpoint": r"C:\Program Files\Microsoft Office\root\Office16\POWERPNT.EXE",
            "outlook": r"C:\Program Files\Microsoft Office\root\Office16\OUTLOOK.EXE",
            "onenote": r"C:\Program Files\Microsoft Office\root\Office16\ONENOTE.EXE",
            
            # Utility
            "notepad": "notepad",
            "notepad++": r"C:\Program Files\Notepad++\notepad++.exe",
            "rechner": "calc",
            "calculator": "calc",
            "taschenrechner": "calc",
            "explorer": "explorer",
            "datei explorer": "explorer",
            "einstellungen": "ms-settings:",
            "settings": "ms-settings:",
            "task manager": "taskmgr",
            "paint": "mspaint",
            "snipping tool": "snippingtool",
            
            # System
            "systemsteuerung": "control",
            "control panel": "control",
            "geraetemanager": "devmgmt.msc",
            "device manager": "devmgmt.msc",
            "disk management": "diskmgmt.msc",
            "registry": "regedit",
        }
        
        # Dynamisch Benutzer-Pfad einfuegen
        self.username = os.getenv("USERNAME") or os.getenv("USER") or "User"
        self.home = os.path.expanduser("~")
    
    # ===== APP STEUERUNG =====
    
    def open_application(self, app_name: str) -> str:
        """Oeffnet eine Anwendung"""
        app_name = app_name.lower().strip()
        
        # Direkter Match
        if app_name in self.apps:
            path = self.apps[app_name]
            return self._launch(path, app_name)
        
        # Teilmatch
        for name, path in self.apps.items():
            if app_name in name or name in app_name:
                return self._launch(path, name)
        
        # Versuche direkt zu starten
        try:
            if self.is_windows:
                os.startfile(app_name)
            else:
                subprocess.Popen([app_name])
            return f"[OK] {app_name} wird gestartet..."
        except:
            return f"[!] App '{app_name}' nicht gefunden"
    
    def _launch(self, path: str, name: str) -> str:
        """Startet eine App mit Pfad"""
        try:
            if self.is_windows:
                if path.startswith("ms-"):  # Windows URI
                    os.system(f'start "" "{path}"')
                elif path.endswith(".exe") or "\\" in path:
                    if os.path.exists(path):
                        subprocess.Popen(path, shell=True)
                    else:
                        os.system(f'start "" "{path}"')
                else:
                    os.system(f'start {path}')
            else:
                subprocess.Popen([path], shell=True)
            
            return f"[OK] {name.title()} wird gestartet..."
        except Exception as e:
            return f"[!] Konnte {name} nicht starten: {e}"
    
    def close_application(self, app_name: str) -> str:
        """Schliesst eine Anwendung"""
        app_name = app_name.lower().strip()
        
        # Finde Prozess-Namen
        process_names = {
            "chrome": "chrome.exe",
            "firefox": "firefox.exe",
            "edge": "msedge.exe",
            "discord": "Discord.exe",
            "spotify": "Spotify.exe",
            "vscode": "Code.exe",
            "code": "Code.exe",
            "visual studio": "devenv.exe",
            "word": "WINWORD.EXE",
            "excel": "EXCEL.EXE",
            "steam": "Steam.exe",
            "teams": "Teams.exe",
            "slack": "slack.exe",
            "notepad": "notepad.exe",
            "vlc": "vlc.exe",
        }
        
        proc_name = process_names.get(app_name, f"{app_name}.exe")
        
        killed = False
        for proc in psutil.process_iter(['name']):
            if proc.info['name'] and proc_name.lower() in proc.info['name'].lower():
                try:
                    proc.terminate()
                    killed = True
                except:
                    pass
        
        if killed:
            return f"[OK] {app_name.title()} geschlossen"
        return f"[--] {app_name.title()} laeuft nicht"
    
    def list_running_apps(self) -> List[str]:
        """Listet laufende Apps"""
        apps = set()
        for proc in psutil.process_iter(['name']):
            name = proc.info['name']
            if name and not name.startswith(('svchost', 'System', 'Registry', 'csrss')):
                apps.add(name)
        return sorted(list(apps))
    
    # ===== SYSTEM INFO =====
    
    def get_system_info(self) -> dict:
        """Holt System-Informationen"""
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        # Batterie (falls vorhanden)
        battery = None
        if hasattr(psutil, 'sensors_battery'):
            bat = psutil.sensors_battery()
            if bat:
                battery = {
                    "percent": bat.percent,
                    "plugged": bat.power_plugged,
                    "time_left": bat.secsleft // 60 if bat.secsleft > 0 else None
                }
        
        return {
            "os": f"{self.os_type} {platform.release()}",
            "hostname": platform.node(),
            "cpu": {
                "usage": cpu_percent,
                "cores": psutil.cpu_count(),
                "freq": psutil.cpu_freq().current if psutil.cpu_freq() else 0
            },
            "memory": {
                "total_gb": round(memory.total / (1024**3), 1),
                "used_gb": round(memory.used / (1024**3), 1),
                "percent": memory.percent
            },
            "disk": {
                "total_gb": round(disk.total / (1024**3), 1),
                "used_gb": round(disk.used / (1024**3), 1),
                "percent": round(disk.percent, 1)
            },
            "battery": battery
        }
    
    def get_status_text(self) -> str:
        """Formatierter System-Status"""
        info = self.get_system_info()
        
        text = f"""
SYSTEM STATUS
{'='*40}

System: {info['os']} ({info['hostname']})

CPU:
   - Auslastung: {info['cpu']['usage']}%
   - Kerne: {info['cpu']['cores']}
   - Frequenz: {info['cpu']['freq']:.0f} MHz

RAM:
   - Verwendet: {info['memory']['used_gb']} / {info['memory']['total_gb']} GB
   - Auslastung: {info['memory']['percent']}%

Festplatte:
   - Verwendet: {info['disk']['used_gb']} / {info['disk']['total_gb']} GB
   - Auslastung: {info['disk']['percent']}%
"""
        
        if info['battery']:
            bat = info['battery']
            status = "Am Netz" if bat['plugged'] else "Batterie"
            time_str = f" ({bat['time_left']} Min uebrig)" if bat['time_left'] else ""
            text += f"\nAkku: {bat['percent']}% {status}{time_str}\n"
        
        return text
    
    # ===== SYSTEM-BEFEHLE =====
    
    def shutdown(self, delay: int = 60) -> str:
        """Faehrt Computer herunter"""
        if self.is_windows:
            os.system(f"shutdown /s /t {delay}")
        else:
            os.system(f"shutdown -h +{delay//60}")
        return f"[!] Computer wird in {delay} Sekunden heruntergefahren"
    
    def restart(self, delay: int = 60) -> str:
        """Startet Computer neu"""
        if self.is_windows:
            os.system(f"shutdown /r /t {delay}")
        else:
            os.system(f"shutdown -r +{delay//60}")
        return f"[!] Computer wird in {delay} Sekunden neugestartet"
    
    def cancel_shutdown(self) -> str:
        """Bricht Shutdown ab"""
        if self.is_windows:
            os.system("shutdown /a")
        else:
            os.system("shutdown -c")
        return "[OK] Shutdown abgebrochen"
    
    def sleep_mode(self) -> str:
        """Versetzt Computer in Ruhezustand"""
        if self.is_windows:
            os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")
        elif self.is_mac:
            os.system("pmset sleepnow")
        else:
            os.system("systemctl suspend")
        return "[OK] Computer schlaeft..."
    
    def lock(self) -> str:
        """Sperrt Bildschirm"""
        if self.is_windows:
            os.system("rundll32.exe user32.dll,LockWorkStation")
        elif self.is_mac:
            os.system("pmset displaysleepnow")
        else:
            os.system("xdg-screensaver lock")
        return "[OK] Bildschirm gesperrt"
    
    # ===== LAUTSTAERKE & DISPLAY =====
    
    def set_sys_volume(self, level: int) -> str:
        """Setzt Systemlautstaerke (0-100)"""
        level = max(0, min(100, level))
        
        if self.is_windows:
            try:
                from ctypes import cast, POINTER
                from comtypes import CLSCTX_ALL
                from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
                
                devices = AudioUtilities.GetSpeakers()
                interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
                volume = cast(interface, POINTER(IAudioEndpointVolume))
                volume.SetMasterVolumeLevelScalar(level / 100, None)
                return f"[OK] Lautstaerke: {level}%"
            except:
                # Fallback: nircmd
                os.system(f"nircmd.exe setsysvolume {int(level * 655.35)}")
                return f"[OK] Lautstaerke: {level}%"
        else:
            os.system(f"amixer -D pulse sset Master {level}%")
            return f"[OK] Lautstaerke: {level}%"
    
    def mute(self) -> str:
        """Stummschalten"""
        if self.is_windows:
            try:
                from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
                from ctypes import cast, POINTER
                from comtypes import CLSCTX_ALL
                
                devices = AudioUtilities.GetSpeakers()
                interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
                volume = cast(interface, POINTER(IAudioEndpointVolume))
                volume.SetMute(1, None)
            except:
                os.system("nircmd.exe mutesysvolume 1")
        return "[OK] Stummgeschaltet"
    
    def unmute(self) -> str:
        """Stummschaltung aufheben"""
        if self.is_windows:
            try:
                from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
                from ctypes import cast, POINTER
                from comtypes import CLSCTX_ALL
                
                devices = AudioUtilities.GetSpeakers()
                interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
                volume = cast(interface, POINTER(IAudioEndpointVolume))
                volume.SetMute(0, None)
            except:
                os.system("nircmd.exe mutesysvolume 0")
        return "[OK] Laut"
    
    def set_sys_brightness(self, level: int) -> str:
        """Setzt Bildschirmhelligkeit (0-100)"""
        level = max(0, min(100, level))
        
        try:
            import screen_brightness_control as sbc
            sbc.set_brightness(level)
            return f"[OK] Helligkeit: {level}%"
        except:
            if self.is_windows:
                # PowerShell Fallback
                ps_cmd = f'(Get-WmiObject -Namespace root/WMI -Class WmiMonitorBrightnessMethods).WmiSetBrightness(1,{level})'
                subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True)
            return f"[OK] Helligkeit: {level}%"
    
    # ===== DATEIEN & ORDNER =====
    
    def open_folder(self, path: str) -> str:
        """Oeffnet Ordner im Explorer"""
        # Pfad-Aliase
        aliases = {
            "downloads": os.path.join(self.home, "Downloads"),
            "dokumente": os.path.join(self.home, "Documents"),
            "documents": os.path.join(self.home, "Documents"),
            "desktop": os.path.join(self.home, "Desktop"),
            "bilder": os.path.join(self.home, "Pictures"),
            "pictures": os.path.join(self.home, "Pictures"),
            "musik": os.path.join(self.home, "Music"),
            "music": os.path.join(self.home, "Music"),
            "videos": os.path.join(self.home, "Videos"),
        }
        
        actual_path = aliases.get(path.lower(), path)
        
        if os.path.exists(actual_path):
            if self.is_windows:
                os.startfile(actual_path)
            elif self.is_mac:
                subprocess.run(["open", actual_path])
            else:
                subprocess.run(["xdg-open", actual_path])
            return f"[OK] {actual_path} geoeffnet"
        return f"[!] Ordner nicht gefunden: {path}"
    
    def empty_trash(self) -> str:
        """Leert Papierkorb"""
        if self.is_windows:
            os.system('PowerShell.exe -Command "Clear-RecycleBin -Force"')
        elif self.is_mac:
            os.system("rm -rf ~/.Trash/*")
        else:
            os.system("rm -rf ~/.local/share/Trash/*")
        return "[OK] Papierkorb geleert"


# Globale Instanz
_system = None

def get_system() -> SystemController:
    global _system
    if _system is None:
        _system = SystemController()
    return _system


# ===== ENGLISH FUNCTION NAMES (Windows compatible) =====

def open_app(app: str) -> str:
    return get_system().open_application(app)

def close_app(app: str) -> str:
    return get_system().close_application(app)

def system_status() -> str:
    return get_system().get_status_text()

def shutdown_pc(seconds: int = 60) -> str:
    return get_system().shutdown(seconds)

def restart_pc(seconds: int = 60) -> str:
    return get_system().restart(seconds)

def cancel_shutdown_pc() -> str:
    return get_system().cancel_shutdown()

def lock_screen() -> str:
    return get_system().lock()

def sleep_mode() -> str:
    return get_system().sleep_mode()

def set_volume(level: int) -> str:
    return get_system().set_sys_volume(level)

def mute_volume() -> str:
    return get_system().mute()

def unmute_volume() -> str:
    return get_system().unmute()

def set_brightness(level: int) -> str:
    return get_system().set_sys_brightness(level)

def open_directory(path: str) -> str:
    return get_system().open_folder(path)

def empty_recycle_bin() -> str:
    return get_system().empty_trash()


# ===== GERMAN ALIASES (backwards compatible) =====

oeffne = open_app
schliesse = close_app
herunterfahren = shutdown_pc
neustart = restart_pc
abbrechen = cancel_shutdown_pc
sperren = lock_screen
ruhezustand = sleep_mode
lautstaerke = set_volume
stumm = mute_volume
laut = unmute_volume
helligkeit = set_brightness
ordner = open_directory
papierkorb_leeren = empty_recycle_bin
