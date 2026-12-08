"""
ULTRON Calendar Integration Module
Google Calendar & lokale Kalender-Verwaltung

Author: Jonas Roelcke / Atticus AI
"""

import os
import json
import pickle
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from dataclasses import dataclass, asdict
from pathlib import Path

# Google Calendar API (optional)
try:
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    GOOGLE_AVAILABLE = True
except ImportError:
    GOOGLE_AVAILABLE = False


# =============================================================================
# DATA CLASSES
# =============================================================================

@dataclass
class CalendarEvent:
    """Ein Kalender-Ereignis"""
    id: str
    title: str
    description: str
    start: datetime
    end: datetime
    location: str = ""
    reminder_minutes: int = 15
    all_day: bool = False
    recurring: bool = False
    source: str = "local"  # 'local', 'google', 'outlook'
    
    def to_dict(self) -> dict:
        return {
            **asdict(self),
            'start': self.start.isoformat(),
            'end': self.end.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'CalendarEvent':
        data['start'] = datetime.fromisoformat(data['start'])
        data['end'] = datetime.fromisoformat(data['end'])
        return cls(**data)
    
    def is_today(self) -> bool:
        return self.start.date() == datetime.now().date()
    
    def is_upcoming(self, hours: int = 24) -> bool:
        now = datetime.now()
        return now <= self.start <= now + timedelta(hours=hours)
    
    def format_time(self) -> str:
        if self.all_day:
            return "Ganztägig"
        return f"{self.start.strftime('%H:%M')} - {self.end.strftime('%H:%M')}"
    
    def format_date(self) -> str:
        weekdays = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]
        return f"{weekdays[self.start.weekday()]}, {self.start.strftime('%d.%m.%Y')}"


# =============================================================================
# LOCAL CALENDAR STORAGE
# =============================================================================

class LocalCalendar:
    """Lokale Kalender-Speicherung"""
    
    def __init__(self, storage_path: str = None):
        self.storage_path = Path(storage_path or os.path.expanduser("~/.ultron/calendar.json"))
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        self.events: List[CalendarEvent] = []
        self._load()
    
    def _load(self):
        """Lädt Events aus der Datei"""
        if self.storage_path.exists():
            try:
                with open(self.storage_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.events = [CalendarEvent.from_dict(e) for e in data]
            except Exception as e:
                print(f"Fehler beim Laden des Kalenders: {e}")
                self.events = []
    
    def _save(self):
        """Speichert Events in die Datei"""
        try:
            with open(self.storage_path, 'w', encoding='utf-8') as f:
                json.dump([e.to_dict() for e in self.events], f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Fehler beim Speichern des Kalenders: {e}")
    
    def add_event(self, event: CalendarEvent) -> bool:
        """Fügt ein Event hinzu"""
        self.events.append(event)
        self._save()
        return True
    
    def remove_event(self, event_id: str) -> bool:
        """Entfernt ein Event"""
        original_count = len(self.events)
        self.events = [e for e in self.events if e.id != event_id]
        if len(self.events) < original_count:
            self._save()
            return True
        return False
    
    def update_event(self, event: CalendarEvent) -> bool:
        """Aktualisiert ein Event"""
        for i, e in enumerate(self.events):
            if e.id == event.id:
                self.events[i] = event
                self._save()
                return True
        return False
    
    def get_events(self, start: datetime = None, end: datetime = None) -> List[CalendarEvent]:
        """Holt Events in einem Zeitraum"""
        if start is None:
            start = datetime.now()
        if end is None:
            end = start + timedelta(days=7)
        
        return [e for e in self.events if start <= e.start <= end]
    
    def get_today(self) -> List[CalendarEvent]:
        """Holt alle Events für heute"""
        return [e for e in self.events if e.is_today()]
    
    def get_upcoming(self, hours: int = 24) -> List[CalendarEvent]:
        """Holt kommende Events"""
        return [e for e in self.events if e.is_upcoming(hours)]
    
    def search(self, query: str) -> List[CalendarEvent]:
        """Sucht nach Events"""
        query = query.lower()
        return [e for e in self.events 
                if query in e.title.lower() or query in e.description.lower()]


# =============================================================================
# GOOGLE CALENDAR INTEGRATION
# =============================================================================

class GoogleCalendarIntegration:
    """Integration mit Google Calendar API"""
    
    SCOPES = ['https://www.googleapis.com/auth/calendar']
    
    def __init__(self, credentials_path: str = None, token_path: str = None):
        self.credentials_path = credentials_path or os.path.expanduser("~/.ultron/google_credentials.json")
        self.token_path = token_path or os.path.expanduser("~/.ultron/google_token.pickle")
        self.service = None
        self._authenticated = False
    
    def is_available(self) -> bool:
        """Prüft ob Google Calendar verfügbar ist"""
        return GOOGLE_AVAILABLE and os.path.exists(self.credentials_path)
    
    def authenticate(self) -> bool:
        """Authentifiziert mit Google"""
        if not GOOGLE_AVAILABLE:
            print("Google API nicht installiert. Führe aus: pip install google-api-python-client google-auth-oauthlib")
            return False
        
        if not os.path.exists(self.credentials_path):
            print(f"Google Credentials nicht gefunden: {self.credentials_path}")
            print("Erstelle ein Projekt in der Google Cloud Console und lade credentials.json herunter.")
            return False
        
        creds = None
        
        # Lade gespeicherten Token
        if os.path.exists(self.token_path):
            with open(self.token_path, 'rb') as token:
                creds = pickle.load(token)
        
        # Wenn keine gültigen Credentials, authentifiziere neu
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_path, self.SCOPES)
                creds = flow.run_local_server(port=0)
            
            # Speichere Token
            with open(self.token_path, 'wb') as token:
                pickle.dump(creds, token)
        
        self.service = build('calendar', 'v3', credentials=creds)
        self._authenticated = True
        return True
    
    def _ensure_authenticated(self) -> bool:
        """Stellt sicher dass authentifiziert"""
        if not self._authenticated:
            return self.authenticate()
        return True
    
    def get_events(self, start: datetime = None, end: datetime = None, max_results: int = 10) -> List[CalendarEvent]:
        """Holt Events von Google Calendar"""
        if not self._ensure_authenticated():
            return []
        
        if start is None:
            start = datetime.utcnow()
        if end is None:
            end = start + timedelta(days=7)
        
        try:
            events_result = self.service.events().list(
                calendarId='primary',
                timeMin=start.isoformat() + 'Z',
                timeMax=end.isoformat() + 'Z',
                maxResults=max_results,
                singleEvents=True,
                orderBy='startTime'
            ).execute()
            
            events = events_result.get('items', [])
            
            result = []
            for event in events:
                start_str = event['start'].get('dateTime', event['start'].get('date'))
                end_str = event['end'].get('dateTime', event['end'].get('date'))
                
                # Parse datetime
                try:
                    if 'T' in start_str:
                        start_dt = datetime.fromisoformat(start_str.replace('Z', '+00:00'))
                        end_dt = datetime.fromisoformat(end_str.replace('Z', '+00:00'))
                        all_day = False
                    else:
                        start_dt = datetime.strptime(start_str, '%Y-%m-%d')
                        end_dt = datetime.strptime(end_str, '%Y-%m-%d')
                        all_day = True
                except:
                    continue
                
                result.append(CalendarEvent(
                    id=event['id'],
                    title=event.get('summary', 'Ohne Titel'),
                    description=event.get('description', ''),
                    start=start_dt,
                    end=end_dt,
                    location=event.get('location', ''),
                    all_day=all_day,
                    source='google'
                ))
            
            return result
            
        except Exception as e:
            print(f"Google Calendar Fehler: {e}")
            return []
    
    def add_event(self, event: CalendarEvent) -> Optional[str]:
        """Fügt ein Event zu Google Calendar hinzu"""
        if not self._ensure_authenticated():
            return None
        
        try:
            body = {
                'summary': event.title,
                'description': event.description,
                'location': event.location,
                'start': {
                    'dateTime': event.start.isoformat(),
                    'timeZone': 'Europe/Berlin',
                },
                'end': {
                    'dateTime': event.end.isoformat(),
                    'timeZone': 'Europe/Berlin',
                },
                'reminders': {
                    'useDefault': False,
                    'overrides': [
                        {'method': 'popup', 'minutes': event.reminder_minutes},
                    ],
                },
            }
            
            if event.all_day:
                body['start'] = {'date': event.start.strftime('%Y-%m-%d')}
                body['end'] = {'date': event.end.strftime('%Y-%m-%d')}
            
            created = self.service.events().insert(calendarId='primary', body=body).execute()
            return created.get('id')
            
        except Exception as e:
            print(f"Fehler beim Erstellen: {e}")
            return None
    
    def delete_event(self, event_id: str) -> bool:
        """Löscht ein Event"""
        if not self._ensure_authenticated():
            return False
        
        try:
            self.service.events().delete(calendarId='primary', eventId=event_id).execute()
            return True
        except Exception as e:
            print(f"Fehler beim Löschen: {e}")
            return False


# =============================================================================
# UNIFIED CALENDAR MANAGER
# =============================================================================

class CalendarManager:
    """Verwaltet alle Kalender-Quellen"""
    
    def __init__(self):
        self.local = LocalCalendar()
        self.google = GoogleCalendarIntegration()
        self._event_counter = 0
    
    def _generate_id(self) -> str:
        """Generiert eine eindeutige Event-ID"""
        self._event_counter += 1
        return f"ultron_{datetime.now().strftime('%Y%m%d%H%M%S')}_{self._event_counter}"
    
    def create_event(
        self,
        title: str,
        start: datetime,
        end: datetime = None,
        description: str = "",
        location: str = "",
        reminder_minutes: int = 15,
        all_day: bool = False,
        sync_google: bool = False
    ) -> CalendarEvent:
        """
        Erstellt ein neues Event
        
        Args:
            title: Titel des Events
            start: Startzeit
            end: Endzeit (Standard: 1 Stunde nach Start)
            description: Beschreibung
            location: Ort
            reminder_minutes: Erinnerung in Minuten vorher
            all_day: Ganztägiges Event
            sync_google: Zu Google Calendar hinzufügen
        """
        if end is None:
            end = start + timedelta(hours=1)
        
        event = CalendarEvent(
            id=self._generate_id(),
            title=title,
            description=description,
            start=start,
            end=end,
            location=location,
            reminder_minutes=reminder_minutes,
            all_day=all_day,
            source="local"
        )
        
        # Lokal speichern
        self.local.add_event(event)
        
        # Optional zu Google hinzufügen
        if sync_google and self.google.is_available():
            google_id = self.google.add_event(event)
            if google_id:
                event.id = google_id
                event.source = "google"
                self.local.update_event(event)
        
        return event
    
    def get_today(self, include_google: bool = True) -> List[CalendarEvent]:
        """Holt alle Events für heute"""
        events = self.local.get_today()
        
        if include_google and self.google.is_available():
            today = datetime.now().replace(hour=0, minute=0, second=0)
            tomorrow = today + timedelta(days=1)
            google_events = self.google.get_events(today, tomorrow)
            
            # Merge ohne Duplikate
            existing_ids = {e.id for e in events}
            for ge in google_events:
                if ge.id not in existing_ids:
                    events.append(ge)
        
        return sorted(events, key=lambda e: e.start)
    
    def get_upcoming(self, days: int = 7, include_google: bool = True) -> List[CalendarEvent]:
        """Holt kommende Events"""
        now = datetime.now()
        end = now + timedelta(days=days)
        
        events = self.local.get_events(now, end)
        
        if include_google and self.google.is_available():
            google_events = self.google.get_events(now, end)
            existing_ids = {e.id for e in events}
            for ge in google_events:
                if ge.id not in existing_ids:
                    events.append(ge)
        
        return sorted(events, key=lambda e: e.start)
    
    def delete_event(self, event_id: str) -> bool:
        """Löscht ein Event"""
        # Lokal löschen
        local_deleted = self.local.remove_event(event_id)
        
        # Wenn es ein Google Event ist, auch dort löschen
        if self.google.is_available():
            self.google.delete_event(event_id)
        
        return local_deleted
    
    def search(self, query: str) -> List[CalendarEvent]:
        """Sucht nach Events"""
        return self.local.search(query)
    
    def get_next_event(self) -> Optional[CalendarEvent]:
        """Holt das nächste anstehende Event"""
        upcoming = self.get_upcoming(days=1)
        now = datetime.now()
        
        for event in upcoming:
            if event.start > now:
                return event
        
        return None
    
    def format_agenda(self, events: List[CalendarEvent]) -> str:
        """Formatiert eine Liste von Events als Text"""
        if not events:
            return "Keine Termine gefunden."
        
        lines = []
        current_date = None
        
        for event in events:
            event_date = event.start.date()
            
            if event_date != current_date:
                current_date = event_date
                lines.append(f"\n📅 {event.format_date()}")
            
            time_str = event.format_time()
            location_str = f" 📍 {event.location}" if event.location else ""
            lines.append(f"  • {time_str}: {event.title}{location_str}")
        
        return "\n".join(lines)


# =============================================================================
# NATURAL LANGUAGE PARSER
# =============================================================================

class NaturalDateParser:
    """Parst natürliche Sprache zu Datetime"""
    
    WEEKDAYS = {
        'montag': 0, 'dienstag': 1, 'mittwoch': 2, 'donnerstag': 3,
        'freitag': 4, 'samstag': 5, 'sonntag': 6
    }
    
    @classmethod
    def parse(cls, text: str) -> Optional[datetime]:
        """
        Parst natürliche Zeitangaben
        
        Beispiele:
        - "morgen um 15 Uhr"
        - "nächsten Montag"
        - "in 2 Stunden"
        - "am 25.12. um 18:00"
        """
        text = text.lower()
        now = datetime.now()
        
        # "heute"
        if 'heute' in text:
            result = now
        # "morgen"
        elif 'morgen' in text:
            result = now + timedelta(days=1)
        # "übermorgen"
        elif 'übermorgen' in text:
            result = now + timedelta(days=2)
        # Wochentage
        else:
            result = now
            for day, idx in cls.WEEKDAYS.items():
                if day in text:
                    days_ahead = idx - now.weekday()
                    if days_ahead <= 0:
                        days_ahead += 7
                    result = now + timedelta(days=days_ahead)
                    break
        
        # Zeit extrahieren
        import re
        
        # Format: "um 15 Uhr" oder "um 15:30"
        time_match = re.search(r'um\s+(\d{1,2})(?::(\d{2}))?\s*(?:uhr)?', text)
        if time_match:
            hour = int(time_match.group(1))
            minute = int(time_match.group(2)) if time_match.group(2) else 0
            result = result.replace(hour=hour, minute=minute, second=0)
        
        # Format: "in X Stunden"
        hours_match = re.search(r'in\s+(\d+)\s*stunden?', text)
        if hours_match:
            hours = int(hours_match.group(1))
            result = now + timedelta(hours=hours)
        
        # Format: "in X Minuten"
        minutes_match = re.search(r'in\s+(\d+)\s*minuten?', text)
        if minutes_match:
            minutes = int(minutes_match.group(1))
            result = now + timedelta(minutes=minutes)
        
        return result


# =============================================================================
# CONVENIENCE FUNCTIONS
# =============================================================================

_calendar_manager = None

def get_calendar_manager() -> CalendarManager:
    """Gibt die globale Calendar Manager Instanz zurück"""
    global _calendar_manager
    if _calendar_manager is None:
        _calendar_manager = CalendarManager()
    return _calendar_manager

def add_event(title: str, when: str, duration_hours: float = 1) -> CalendarEvent:
    """Schnell ein Event hinzufügen"""
    start = NaturalDateParser.parse(when) or datetime.now()
    end = start + timedelta(hours=duration_hours)
    return get_calendar_manager().create_event(title=title, start=start, end=end)

def get_today_agenda() -> str:
    """Holt die Agenda für heute"""
    events = get_calendar_manager().get_today()
    return get_calendar_manager().format_agenda(events)

def get_next_appointment() -> Optional[CalendarEvent]:
    """Holt den nächsten Termin"""
    return get_calendar_manager().get_next_event()


# =============================================================================
# TEST
# =============================================================================

if __name__ == "__main__":
    manager = get_calendar_manager()
    
    # Test: Event erstellen
    print("=== Kalender Test ===")
    
    event = manager.create_event(
        title="Meeting mit Team",
        start=datetime.now() + timedelta(hours=2),
        description="Wöchentliches Standup",
        location="Konferenzraum A"
    )
    print(f"Event erstellt: {event.title} am {event.format_date()}")
    
    # Test: Heutige Events
    print("\n=== Heute ===")
    print(manager.format_agenda(manager.get_today()))
    
    # Test: Natural Language Parsing
    print("\n=== Natural Language ===")
    test_phrases = ["morgen um 15 Uhr", "nächsten Montag", "in 2 Stunden"]
    for phrase in test_phrases:
        result = NaturalDateParser.parse(phrase)
        print(f"'{phrase}' -> {result}")
