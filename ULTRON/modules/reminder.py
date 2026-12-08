# -*- coding: utf-8 -*-
"""
ULTRON Reminder & Timer Module
==============================
Erinnerungen, Timer, Alarme
"""

import os
import json
import threading
import time
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import re

# Plattform-spezifische Benachrichtigungen
try:
    from plyer import notification
    HAS_PLYER = True
except:
    HAS_PLYER = False

try:
    import winsound
    HAS_WINSOUND = True
except:
    HAS_WINSOUND = False


class ReminderManager:
    """Erinnerungs- und Timer-Manager"""
    
    def __init__(self, speak_func=None, config_path: str = "config.json"):
        self.config = self._load_config(config_path)
        self.speak = speak_func  # Funktion zum Sprechen
        
        # Speicher
        self.reminders_file = "data/reminders.json"
        self.reminders = self._load_reminders()
        self.timers = {}  # Aktive Timer
        self.alarms = {}  # Aktive Alarme
        
        # Thread fuer Hintergrund-Checks
        self.running = True
        self.check_thread = threading.Thread(target=self._background_check, daemon=True)
        self.check_thread.start()
    
    def _load_config(self, path: str) -> dict:
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    
    def _load_reminders(self) -> List[dict]:
        """Laedt gespeicherte Erinnerungen"""
        try:
            os.makedirs("data", exist_ok=True)
            with open(self.reminders_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return []
    
    def _save_reminders(self):
        """Speichert Erinnerungen"""
        os.makedirs("data", exist_ok=True)
        with open(self.reminders_file, 'w', encoding='utf-8') as f:
            json.dump(self.reminders, f, ensure_ascii=False, indent=2)
    
    def _notify(self, title: str, message: str):
        """Zeigt Benachrichtigung"""
        # Desktop-Notification
        if HAS_PLYER:
            try:
                notification.notify(
                    title=f"ULTRON: {title}",
                    message=message,
                    timeout=10
                )
            except:
                pass
        
        # Sound
        if HAS_WINSOUND:
            try:
                winsound.PlaySound("SystemExclamation", winsound.SND_ALIAS)
            except:
                pass
        
        # Sprechen
        if self.speak:
            self.speak(f"{title}. {message}")
        
        print(f"\n[!] {title}: {message}\n")
    
    def _background_check(self):
        """Hintergrund-Thread fuer Erinnerungen"""
        while self.running:
            now = datetime.now()
            
            # Pruefe Erinnerungen
            for reminder in self.reminders[:]:
                remind_time = datetime.fromisoformat(reminder["time"])
                
                if now >= remind_time and not reminder.get("triggered"):
                    self._notify("Erinnerung", reminder["message"])
                    reminder["triggered"] = True
                    
                    # Wiederholende Erinnerung?
                    if reminder.get("repeat"):
                        # Naechster Zeitpunkt
                        interval = reminder.get("repeat_interval", 86400)  # Default: 1 Tag
                        reminder["time"] = (remind_time + timedelta(seconds=interval)).isoformat()
                        reminder["triggered"] = False
                    
                    self._save_reminders()
            
            # Entferne abgelaufene, nicht-wiederholende
            self.reminders = [r for r in self.reminders if not r.get("triggered") or r.get("repeat")]
            
            time.sleep(30)  # Pruefe alle 30 Sekunden
    
    def _parse_time(self, time_str: str) -> Optional[datetime]:
        """Parst natuerliche Zeitangaben"""
        time_str = time_str.lower().strip()
        now = datetime.now()
        
        # Relative Zeiten
        # "in X minuten/stunden"
        match = re.search(r"in (\d+)\s*(minute|minuten|min|stunde|stunden|std|sekunde|sekunden|sek)", time_str)
        if match:
            amount = int(match.group(1))
            unit = match.group(2)
            
            if "min" in unit:
                return now + timedelta(minutes=amount)
            elif "stunde" in unit or "std" in unit:
                return now + timedelta(hours=amount)
            elif "sek" in unit:
                return now + timedelta(seconds=amount)
        
        # "morgen um X"
        if "morgen" in time_str:
            match = re.search(r"(\d{1,2})[:\.]?(\d{2})?", time_str)
            if match:
                hour = int(match.group(1))
                minute = int(match.group(2)) if match.group(2) else 0
                tomorrow = now + timedelta(days=1)
                return tomorrow.replace(hour=hour, minute=minute, second=0, microsecond=0)
            else:
                # Morgen gleiche Zeit
                return now + timedelta(days=1)
        
        # "um X uhr"
        match = re.search(r"um\s*(\d{1,2})[:\.]?(\d{2})?\s*(uhr)?", time_str)
        if match:
            hour = int(match.group(1))
            minute = int(match.group(2)) if match.group(2) else 0
            target = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
            if target <= now:
                target += timedelta(days=1)  # Naechster Tag wenn Zeit vorbei
            return target
        
        # Exakte Zeit "14:30" oder "14.30"
        match = re.search(r"^(\d{1,2})[:.](\d{2})$", time_str)
        if match:
            hour = int(match.group(1))
            minute = int(match.group(2))
            target = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
            if target <= now:
                target += timedelta(days=1)
            return target
        
        return None
    
    # ===== ERINNERUNGEN =====
    
    def add_reminder(self, message: str, time_str: str, repeat: bool = False) -> str:
        """Fuegt Erinnerung hinzu"""
        remind_time = self._parse_time(time_str)
        
        if not remind_time:
            return f"[!] Konnte Zeit nicht verstehen: '{time_str}'"
        
        reminder = {
            "id": len(self.reminders) + 1,
            "message": message,
            "time": remind_time.isoformat(),
            "created": datetime.now().isoformat(),
            "triggered": False,
            "repeat": repeat
        }
        
        self.reminders.append(reminder)
        self._save_reminders()
        
        time_formatted = remind_time.strftime("%d.%m.%Y um %H:%M")
        return f"[OK] Erinnerung erstellt: '{message}' am {time_formatted}"
    
    def list_reminders(self) -> str:
        """Listet alle Erinnerungen"""
        active = [r for r in self.reminders if not r.get("triggered")]
        
        if not active:
            return "[--] Keine aktiven Erinnerungen"
        
        text = f"""
AKTIVE ERINNERUNGEN ({len(active)})
{'='*40}
"""
        
        for r in sorted(active, key=lambda x: x["time"]):
            time_obj = datetime.fromisoformat(r["time"])
            time_str = time_obj.strftime("%d.%m. %H:%M")
            repeat_icon = "[R]" if r.get("repeat") else ""
            text += f"\n#{r['id']} {time_str}: {r['message']} {repeat_icon}"
        
        return text
    
    def delete_reminder(self, reminder_id: int) -> str:
        """Loescht Erinnerung"""
        for i, r in enumerate(self.reminders):
            if r["id"] == reminder_id:
                self.reminders.pop(i)
                self._save_reminders()
                return f"[OK] Erinnerung #{reminder_id} geloescht"
        
        return f"[!] Erinnerung #{reminder_id} nicht gefunden"
    
    def clear_reminders(self) -> str:
        """Loescht alle Erinnerungen"""
        count = len(self.reminders)
        self.reminders = []
        self._save_reminders()
        return f"[OK] {count} Erinnerungen geloescht"
    
    # ===== TIMER =====
    
    def set_timer(self, duration_str: str, name: str = "Timer") -> str:
        """Setzt einen Timer"""
        # Parse Dauer
        duration_str = duration_str.lower()
        seconds = 0
        
        # Stunden
        match = re.search(r"(\d+)\s*(stunde|stunden|std|h)", duration_str)
        if match:
            seconds += int(match.group(1)) * 3600
        
        # Minuten
        match = re.search(r"(\d+)\s*(minute|minuten|min|m)(?!s)", duration_str)
        if match:
            seconds += int(match.group(1)) * 60
        
        # Sekunden
        match = re.search(r"(\d+)\s*(sekunde|sekunden|sek|s)(?!t)", duration_str)
        if match:
            seconds += int(match.group(1))
        
        # Nur Zahl = Minuten
        if seconds == 0:
            match = re.search(r"(\d+)", duration_str)
            if match:
                seconds = int(match.group(1)) * 60
        
        if seconds == 0:
            return "[!] Konnte Dauer nicht verstehen"
        
        # Timer erstellen
        timer_id = len(self.timers) + 1
        end_time = datetime.now() + timedelta(seconds=seconds)
        
        def timer_callback():
            self._notify(f"Timer: {name}", "Zeit ist um!")
            if timer_id in self.timers:
                del self.timers[timer_id]
        
        timer = threading.Timer(seconds, timer_callback)
        timer.start()
        
        self.timers[timer_id] = {
            "name": name,
            "end_time": end_time,
            "thread": timer
        }
        
        # Formatiere Dauer
        mins, secs = divmod(seconds, 60)
        hours, mins = divmod(mins, 60)
        
        if hours:
            duration_text = f"{hours}h {mins}min"
        elif mins:
            duration_text = f"{mins} Minuten"
        else:
            duration_text = f"{secs} Sekunden"
        
        return f"[OK] Timer '{name}' gesetzt fuer {duration_text}"
    
    def list_timers(self) -> str:
        """Listet aktive Timer"""
        if not self.timers:
            return "[--] Keine aktiven Timer"
        
        text = f"""
AKTIVE TIMER
{'='*40}
"""
        now = datetime.now()
        
        for tid, timer in self.timers.items():
            remaining = timer["end_time"] - now
            if remaining.total_seconds() > 0:
                mins, secs = divmod(int(remaining.total_seconds()), 60)
                text += f"\n#{tid} {timer['name']}: {mins}:{secs:02d} verbleibend"
        
        return text
    
    def cancel_timer(self, timer_id: int = None) -> str:
        """Bricht Timer ab"""
        if timer_id is None:
            # Alle abbrechen
            for timer in self.timers.values():
                timer["thread"].cancel()
            count = len(self.timers)
            self.timers = {}
            return f"[OK] {count} Timer abgebrochen"
        
        if timer_id in self.timers:
            self.timers[timer_id]["thread"].cancel()
            name = self.timers[timer_id]["name"]
            del self.timers[timer_id]
            return f"[OK] Timer '{name}' abgebrochen"
        
        return f"[!] Timer #{timer_id} nicht gefunden"
    
    # ===== ALARME =====
    
    def set_alarm(self, time_str: str, name: str = "Alarm") -> str:
        """Setzt einen Alarm"""
        alarm_time = self._parse_time(time_str)
        
        if not alarm_time:
            return "[!] Konnte Zeit nicht verstehen"
        
        seconds_until = (alarm_time - datetime.now()).total_seconds()
        
        if seconds_until <= 0:
            return "[!] Alarmzeit liegt in der Vergangenheit"
        
        alarm_id = len(self.alarms) + 1
        
        def alarm_callback():
            # Wiederholter Alarm-Sound
            for _ in range(5):
                self._notify(f"ALARM: {name}", f"Es ist {alarm_time.strftime('%H:%M')} Uhr!")
                time.sleep(2)
            
            if alarm_id in self.alarms:
                del self.alarms[alarm_id]
        
        alarm_thread = threading.Timer(seconds_until, alarm_callback)
        alarm_thread.start()
        
        self.alarms[alarm_id] = {
            "name": name,
            "time": alarm_time,
            "thread": alarm_thread
        }
        
        return f"[OK] Alarm '{name}' gesetzt fuer {alarm_time.strftime('%H:%M')} Uhr"
    
    def cancel_alarm(self, alarm_id: int = None) -> str:
        """Bricht Alarm ab"""
        if alarm_id is None:
            for alarm in self.alarms.values():
                alarm["thread"].cancel()
            count = len(self.alarms)
            self.alarms = {}
            return f"[OK] {count} Alarme abgebrochen"
        
        if alarm_id in self.alarms:
            self.alarms[alarm_id]["thread"].cancel()
            name = self.alarms[alarm_id]["name"]
            del self.alarms[alarm_id]
            return f"[OK] Alarm '{name}' abgebrochen"
        
        return f"[!] Alarm #{alarm_id} nicht gefunden"
    
    # ===== POMODORO =====
    
    def start_pomodoro(self, work_mins: int = 25, break_mins: int = 5) -> str:
        """Startet Pomodoro-Timer"""
        # Arbeits-Timer
        def work_done():
            self._notify("Pomodoro", f"Arbeitszeit vorbei! {break_mins} Minuten Pause.")
            # Pausen-Timer
            pause_timer = threading.Timer(break_mins * 60, lambda: 
                self._notify("Pomodoro", "Pause vorbei! Bereit fuer die naechste Runde?"))
            pause_timer.start()
        
        work_timer = threading.Timer(work_mins * 60, work_done)
        work_timer.start()
        
        self.timers["pomodoro"] = {
            "name": "Pomodoro",
            "end_time": datetime.now() + timedelta(minutes=work_mins),
            "thread": work_timer
        }
        
        return f"[OK] Pomodoro gestartet: {work_mins} Min Arbeit, dann {break_mins} Min Pause"
    
    def stop(self):
        """Stoppt Hintergrund-Thread"""
        self.running = False
        for timer in self.timers.values():
            timer["thread"].cancel()
        for alarm in self.alarms.values():
            alarm["thread"].cancel()


# Globale Instanz
_reminder_manager = None

def get_reminder_manager(speak_func=None) -> ReminderManager:
    global _reminder_manager
    if _reminder_manager is None:
        _reminder_manager = ReminderManager(speak_func)
    return _reminder_manager


# ===== ENGLISH FUNCTION NAMES (Windows compatible) =====

def remind_me(message: str, when: str) -> str:
    return get_reminder_manager().add_reminder(message, when)

def create_timer(duration: str, name: str = "Timer") -> str:
    return get_reminder_manager().set_timer(duration, name)

def create_alarm(time_str: str, name: str = "Alarm") -> str:
    return get_reminder_manager().set_alarm(time_str, name)

def run_pomodoro(work: int = 25, rest: int = 5) -> str:
    return get_reminder_manager().start_pomodoro(work, rest)

def show_reminders() -> str:
    return get_reminder_manager().list_reminders()

def show_timers() -> str:
    return get_reminder_manager().list_timers()

def stop_timer() -> str:
    return get_reminder_manager().cancel_timer()

def stop_alarm() -> str:
    return get_reminder_manager().cancel_alarm()


# ===== GERMAN ALIASES (backwards compatible) =====

erinnere_mich = remind_me
timer = create_timer
alarm = create_alarm
pomodoro = run_pomodoro
zeige_erinnerungen = show_reminders
zeige_timer = show_timers
stopp_timer = stop_timer
stopp_alarm = stop_alarm
