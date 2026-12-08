"""
ULTRON Notes System Module
Lokale Wissensdatenbank mit Volltextsuche

Author: Jonas Roelcke / Atticus AI
"""

import os
import json
import hashlib
from datetime import datetime
from typing import Optional, List, Dict, Any
from dataclasses import dataclass, asdict, field
from pathlib import Path
import re


# =============================================================================
# DATA CLASSES
# =============================================================================

@dataclass
class Note:
    """Eine einzelne Notiz"""
    id: str
    title: str
    content: str
    tags: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    notebook: str = "Allgemein"
    pinned: bool = False
    archived: bool = False
    
    def to_dict(self) -> dict:
        return {
            **asdict(self),
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Note':
        data['created_at'] = datetime.fromisoformat(data['created_at'])
        data['updated_at'] = datetime.fromisoformat(data['updated_at'])
        if 'tags' not in data:
            data['tags'] = []
        return cls(**data)
    
    def matches(self, query: str) -> bool:
        """Prüft ob die Notiz zur Suche passt"""
        query = query.lower()
        return (
            query in self.title.lower() or
            query in self.content.lower() or
            any(query in tag.lower() for tag in self.tags)
        )
    
    def word_count(self) -> int:
        """Zählt die Wörter"""
        return len(self.content.split())
    
    def preview(self, length: int = 100) -> str:
        """Gibt eine Vorschau des Inhalts"""
        if len(self.content) <= length:
            return self.content
        return self.content[:length].rsplit(' ', 1)[0] + "..."


@dataclass
class Notebook:
    """Ein Notizbuch (Sammlung von Notizen)"""
    name: str
    description: str = ""
    color: str = "#3B82F6"
    icon: str = "📓"
    created_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> dict:
        return {
            **asdict(self),
            'created_at': self.created_at.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Notebook':
        data['created_at'] = datetime.fromisoformat(data['created_at'])
        return cls(**data)


# =============================================================================
# NOTES STORAGE
# =============================================================================

class NotesStorage:
    """Speichert Notizen lokal"""
    
    def __init__(self, storage_dir: str = None):
        self.storage_dir = Path(storage_dir or os.path.expanduser("~/.ultron/notes"))
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        
        self.notes_file = self.storage_dir / "notes.json"
        self.notebooks_file = self.storage_dir / "notebooks.json"
        
        self.notes: Dict[str, Note] = {}
        self.notebooks: Dict[str, Notebook] = {}
        
        self._load()
        self._ensure_default_notebook()
    
    def _load(self):
        """Lädt alle Daten"""
        # Notes laden
        if self.notes_file.exists():
            try:
                with open(self.notes_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.notes = {k: Note.from_dict(v) for k, v in data.items()}
            except Exception as e:
                print(f"Fehler beim Laden der Notizen: {e}")
        
        # Notebooks laden
        if self.notebooks_file.exists():
            try:
                with open(self.notebooks_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.notebooks = {k: Notebook.from_dict(v) for k, v in data.items()}
            except Exception as e:
                print(f"Fehler beim Laden der Notizbücher: {e}")
    
    def _save(self):
        """Speichert alle Daten"""
        try:
            with open(self.notes_file, 'w', encoding='utf-8') as f:
                json.dump({k: v.to_dict() for k, v in self.notes.items()}, f, indent=2, ensure_ascii=False)
            
            with open(self.notebooks_file, 'w', encoding='utf-8') as f:
                json.dump({k: v.to_dict() for k, v in self.notebooks.items()}, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Fehler beim Speichern: {e}")
    
    def _ensure_default_notebook(self):
        """Stellt sicher dass ein Standard-Notizbuch existiert"""
        if "Allgemein" not in self.notebooks:
            self.notebooks["Allgemein"] = Notebook(
                name="Allgemein",
                description="Standard-Notizbuch",
                icon="📓"
            )
            self._save()
    
    def _generate_id(self, title: str) -> str:
        """Generiert eine eindeutige ID"""
        hash_input = f"{title}{datetime.now().isoformat()}"
        return hashlib.md5(hash_input.encode()).hexdigest()[:12]


# =============================================================================
# NOTES MANAGER
# =============================================================================

class NotesManager:
    """Verwaltet alle Notizen"""
    
    def __init__(self, storage_dir: str = None):
        self.storage = NotesStorage(storage_dir)
    
    # --- CRUD Operations ---
    
    def create_note(
        self,
        title: str,
        content: str,
        tags: List[str] = None,
        notebook: str = "Allgemein"
    ) -> Note:
        """Erstellt eine neue Notiz"""
        note = Note(
            id=self.storage._generate_id(title),
            title=title,
            content=content,
            tags=tags or [],
            notebook=notebook
        )
        
        self.storage.notes[note.id] = note
        self.storage._save()
        
        return note
    
    def get_note(self, note_id: str) -> Optional[Note]:
        """Holt eine Notiz nach ID"""
        return self.storage.notes.get(note_id)
    
    def update_note(
        self,
        note_id: str,
        title: str = None,
        content: str = None,
        tags: List[str] = None
    ) -> Optional[Note]:
        """Aktualisiert eine Notiz"""
        note = self.storage.notes.get(note_id)
        if not note:
            return None
        
        if title:
            note.title = title
        if content:
            note.content = content
        if tags is not None:
            note.tags = tags
        
        note.updated_at = datetime.now()
        self.storage._save()
        
        return note
    
    def delete_note(self, note_id: str) -> bool:
        """Löscht eine Notiz"""
        if note_id in self.storage.notes:
            del self.storage.notes[note_id]
            self.storage._save()
            return True
        return False
    
    def archive_note(self, note_id: str) -> bool:
        """Archiviert eine Notiz"""
        note = self.storage.notes.get(note_id)
        if note:
            note.archived = True
            note.updated_at = datetime.now()
            self.storage._save()
            return True
        return False
    
    def pin_note(self, note_id: str) -> bool:
        """Pinnt eine Notiz"""
        note = self.storage.notes.get(note_id)
        if note:
            note.pinned = not note.pinned
            note.updated_at = datetime.now()
            self.storage._save()
            return True
        return False
    
    # --- Notebooks ---
    
    def create_notebook(self, name: str, description: str = "", icon: str = "📓") -> Notebook:
        """Erstellt ein neues Notizbuch"""
        notebook = Notebook(name=name, description=description, icon=icon)
        self.storage.notebooks[name] = notebook
        self.storage._save()
        return notebook
    
    def get_notebooks(self) -> List[Notebook]:
        """Holt alle Notizbücher"""
        return list(self.storage.notebooks.values())
    
    def delete_notebook(self, name: str, delete_notes: bool = False) -> bool:
        """Löscht ein Notizbuch"""
        if name == "Allgemein":
            return False  # Standard-Notizbuch kann nicht gelöscht werden
        
        if name in self.storage.notebooks:
            if delete_notes:
                # Lösche alle Notizen in diesem Notizbuch
                to_delete = [nid for nid, note in self.storage.notes.items() if note.notebook == name]
                for nid in to_delete:
                    del self.storage.notes[nid]
            else:
                # Verschiebe Notizen zu "Allgemein"
                for note in self.storage.notes.values():
                    if note.notebook == name:
                        note.notebook = "Allgemein"
            
            del self.storage.notebooks[name]
            self.storage._save()
            return True
        return False
    
    # --- Search & Query ---
    
    def search(self, query: str, notebook: str = None, include_archived: bool = False) -> List[Note]:
        """Sucht in allen Notizen"""
        results = []
        
        for note in self.storage.notes.values():
            if not include_archived and note.archived:
                continue
            if notebook and note.notebook != notebook:
                continue
            if note.matches(query):
                results.append(note)
        
        # Sortiere: Gepinnte zuerst, dann nach Datum
        results.sort(key=lambda n: (not n.pinned, -n.updated_at.timestamp()))
        
        return results
    
    def get_all(self, notebook: str = None, include_archived: bool = False) -> List[Note]:
        """Holt alle Notizen"""
        results = []
        
        for note in self.storage.notes.values():
            if not include_archived and note.archived:
                continue
            if notebook and note.notebook != notebook:
                continue
            results.append(note)
        
        results.sort(key=lambda n: (not n.pinned, -n.updated_at.timestamp()))
        return results
    
    def get_by_tag(self, tag: str) -> List[Note]:
        """Holt alle Notizen mit einem bestimmten Tag"""
        return [n for n in self.storage.notes.values() if tag.lower() in [t.lower() for t in n.tags]]
    
    def get_recent(self, limit: int = 10) -> List[Note]:
        """Holt die letzten Notizen"""
        notes = [n for n in self.storage.notes.values() if not n.archived]
        notes.sort(key=lambda n: n.updated_at, reverse=True)
        return notes[:limit]
    
    def get_all_tags(self) -> List[str]:
        """Holt alle verwendeten Tags"""
        tags = set()
        for note in self.storage.notes.values():
            tags.update(note.tags)
        return sorted(list(tags))
    
    # --- Import/Export ---
    
    def export_to_markdown(self, note_id: str) -> str:
        """Exportiert eine Notiz als Markdown"""
        note = self.storage.notes.get(note_id)
        if not note:
            return ""
        
        md = f"# {note.title}\n\n"
        
        if note.tags:
            md += f"Tags: {', '.join(note.tags)}\n\n"
        
        md += f"---\n\n{note.content}\n\n---\n\n"
        md += f"*Erstellt: {note.created_at.strftime('%d.%m.%Y %H:%M')}*\n"
        md += f"*Aktualisiert: {note.updated_at.strftime('%d.%m.%Y %H:%M')}*\n"
        
        return md
    
    def import_from_markdown(self, filepath: str, notebook: str = "Allgemein") -> Optional[Note]:
        """Importiert eine Markdown-Datei als Notiz"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Extrahiere Titel (erste Überschrift)
            title_match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
            title = title_match.group(1) if title_match else Path(filepath).stem
            
            # Extrahiere Tags
            tags_match = re.search(r'^Tags:\s*(.+)$', content, re.MULTILINE)
            tags = []
            if tags_match:
                tags = [t.strip() for t in tags_match.group(1).split(',')]
            
            return self.create_note(title=title, content=content, tags=tags, notebook=notebook)
            
        except Exception as e:
            print(f"Import-Fehler: {e}")
            return None
    
    def export_all_to_folder(self, folder: str):
        """Exportiert alle Notizen in einen Ordner"""
        folder_path = Path(folder)
        folder_path.mkdir(parents=True, exist_ok=True)
        
        for note in self.storage.notes.values():
            # Sichere Dateinamen
            safe_title = re.sub(r'[^\w\s-]', '', note.title).strip()
            filepath = folder_path / f"{safe_title}.md"
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(self.export_to_markdown(note.id))
    
    # --- Statistics ---
    
    def get_stats(self) -> Dict[str, Any]:
        """Holt Statistiken"""
        notes = list(self.storage.notes.values())
        
        return {
            "total_notes": len(notes),
            "total_archived": len([n for n in notes if n.archived]),
            "total_pinned": len([n for n in notes if n.pinned]),
            "total_notebooks": len(self.storage.notebooks),
            "total_tags": len(self.get_all_tags()),
            "total_words": sum(n.word_count() for n in notes),
            "notes_by_notebook": {
                nb: len([n for n in notes if n.notebook == nb])
                for nb in self.storage.notebooks.keys()
            }
        }


# =============================================================================
# QUICK CAPTURE
# =============================================================================

class QuickCapture:
    """Schnelle Notiz-Erfassung"""
    
    def __init__(self, notes_manager: NotesManager):
        self.manager = notes_manager
        self.capture_notebook = "Schnellnotizen"
        
        # Erstelle Capture-Notizbuch falls nicht vorhanden
        if self.capture_notebook not in [nb.name for nb in self.manager.get_notebooks()]:
            self.manager.create_notebook(
                self.capture_notebook,
                "Schnell erfasste Notizen",
                "⚡"
            )
    
    def capture(self, text: str) -> Note:
        """Erfasst eine schnelle Notiz"""
        # Extrahiere mögliche Tags (Wörter mit #)
        tags = re.findall(r'#(\w+)', text)
        clean_text = re.sub(r'#\w+', '', text).strip()
        
        # Generiere Titel aus den ersten Wörtern
        words = clean_text.split()[:5]
        title = ' '.join(words) + ('...' if len(clean_text.split()) > 5 else '')
        
        return self.manager.create_note(
            title=title,
            content=clean_text,
            tags=tags,
            notebook=self.capture_notebook
        )
    
    def capture_voice(self, transcription: str) -> Note:
        """Erfasst eine Sprachnotiz"""
        note = self.capture(transcription)
        note.tags.append("sprachnotiz")
        self.manager.storage._save()
        return note


# =============================================================================
# CONVENIENCE FUNCTIONS
# =============================================================================

_notes_manager = None
_quick_capture = None

def get_notes_manager() -> NotesManager:
    """Gibt die globale Notes Manager Instanz zurück"""
    global _notes_manager
    if _notes_manager is None:
        _notes_manager = NotesManager()
    return _notes_manager

def get_quick_capture() -> QuickCapture:
    """Gibt die Quick Capture Instanz zurück"""
    global _quick_capture
    if _quick_capture is None:
        _quick_capture = QuickCapture(get_notes_manager())
    return _quick_capture

def quick_note(text: str) -> Note:
    """Erstellt schnell eine Notiz"""
    return get_quick_capture().capture(text)

def search_notes(query: str) -> List[Note]:
    """Sucht in Notizen"""
    return get_notes_manager().search(query)

def get_recent_notes(limit: int = 5) -> List[Note]:
    """Holt die letzten Notizen"""
    return get_notes_manager().get_recent(limit)


# =============================================================================
# TEST
# =============================================================================

if __name__ == "__main__":
    manager = get_notes_manager()
    
    print("=== Notizen Test ===")
    
    # Erstelle eine Notiz
    note = manager.create_note(
        title="Test Notiz",
        content="Das ist eine Test-Notiz für ULTRON.\n\nMit mehreren Absätzen.",
        tags=["test", "ultron"]
    )
    print(f"Notiz erstellt: {note.title} (ID: {note.id})")
    
    # Quick Capture
    quick = get_quick_capture()
    quick_note = quick.capture("Das ist eine #schnelle Notiz #test")
    print(f"Quick Capture: {quick_note.title}")
    
    # Suche
    print("\n=== Suche 'test' ===")
    results = manager.search("test")
    for r in results:
        print(f"- {r.title}: {r.preview(50)}")
    
    # Stats
    print("\n=== Statistiken ===")
    stats = manager.get_stats()
    print(f"Notizen: {stats['total_notes']}")
    print(f"Tags: {stats['total_tags']}")
    print(f"Wörter: {stats['total_words']}")
