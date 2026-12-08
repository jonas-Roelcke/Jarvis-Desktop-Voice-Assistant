# -*- coding: utf-8 -*-
"""
ULTRON Clipboard Manager
========================
Zwischenablage-Historie und -Management
"""

import os
import json
import threading
import time
from datetime import datetime
from typing import List, Optional
import hashlib

try:
    import pyperclip
    HAS_PYPERCLIP = True
except:
    HAS_PYPERCLIP = False


class ClipboardManager:
    """Zwischenablage-Manager mit Historie"""
    
    def __init__(self, config_path: str = "config.json"):
        self.config = self._load_config(config_path)
        
        # Historie
        self.history_file = "data/clipboard_history.json"
        self.history = self._load_history()
        self.max_history = self.config.get("clipboard", {}).get("max_history", 100)
        
        # Snippets (gespeicherte Texte)
        self.snippets_file = "data/clipboard_snippets.json"
        self.snippets = self._load_snippets()
        
        # Monitoring
        self.monitoring = False
        self.last_content = ""
        self.monitor_thread = None
    
    def _load_config(self, path: str) -> dict:
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    
    def _load_history(self) -> List[dict]:
        try:
            with open(self.history_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return []
    
    def _save_history(self):
        os.makedirs("data", exist_ok=True)
        # Begrenze Geschichte
        self.history = self.history[-self.max_history:]
        with open(self.history_file, 'w', encoding='utf-8') as f:
            json.dump(self.history, f, ensure_ascii=False, indent=2)
    
    def _load_snippets(self) -> dict:
        try:
            with open(self.snippets_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    
    def _save_snippets(self):
        os.makedirs("data", exist_ok=True)
        with open(self.snippets_file, 'w', encoding='utf-8') as f:
            json.dump(self.snippets, f, ensure_ascii=False, indent=2)
    
    def _content_hash(self, content: str) -> str:
        """Generiert Hash fuer Content (zur Duplikat-Erkennung)"""
        return hashlib.md5(content.encode()).hexdigest()[:8]
    
    # ===== GRUNDFUNKTIONEN =====
    
    def copy(self, text: str) -> str:
        """Kopiert Text in Zwischenablage"""
        if not HAS_PYPERCLIP:
            return "[!] pyperclip nicht installiert"
        
        try:
            pyperclip.copy(text)
            self._add_to_history(text)
            preview = text[:50] + "..." if len(text) > 50 else text
            return f"[OK] Kopiert: {preview}"
        except Exception as e:
            return f"[!] Fehler: {e}"
    
    def paste(self) -> str:
        """Gibt Inhalt der Zwischenablage zurueck"""
        if not HAS_PYPERCLIP:
            return "[!] pyperclip nicht installiert"
        
        try:
            content = pyperclip.paste()
            if content:
                return content
            return "[--] Zwischenablage ist leer"
        except Exception as e:
            return f"[!] Fehler: {e}"
    
    def clear(self) -> str:
        """Leert Zwischenablage"""
        if not HAS_PYPERCLIP:
            return "[!] pyperclip nicht installiert"
        
        try:
            pyperclip.copy("")
            return "[OK] Zwischenablage geleert"
        except:
            return "[!] Fehler beim Leeren"
    
    # ===== HISTORIE =====
    
    def _add_to_history(self, content: str):
        """Fuegt zur Historie hinzu"""
        if not content or len(content) > 10000:  # Ignoriere leere/riesige
            return
        
        # Pruefe auf Duplikate
        content_hash = self._content_hash(content)
        for item in self.history[-10:]:  # Letzte 10 pruefen
            if item.get("hash") == content_hash:
                return  # Duplikat
        
        self.history.append({
            "content": content,
            "hash": content_hash,
            "timestamp": datetime.now().isoformat(),
            "length": len(content)
        })
        
        self._save_history()
    
    def get_history(self, count: int = 10) -> str:
        """Zeigt Clipboard-Historie"""
        if not self.history:
            return "[--] Keine Clipboard-Historie"
        
        recent = list(reversed(self.history[-count:]))
        
        text = f"""
CLIPBOARD HISTORIE (letzte {len(recent)})
{'='*40}
"""
        
        for i, item in enumerate(recent, 1):
            timestamp = datetime.fromisoformat(item["timestamp"])
            time_str = timestamp.strftime("%H:%M")
            preview = item["content"][:60].replace("\n", " ")
            if len(item["content"]) > 60:
                preview += "..."
            
            text += f"\n{i}. [{time_str}] {preview}"
        
        return text
    
    def get_history_item(self, index: int) -> str:
        """Holt Item aus Historie (1-basiert, neueste zuerst)"""
        if not self.history:
            return "[--] Keine Historie"
        
        recent = list(reversed(self.history))
        
        if index < 1 or index > len(recent):
            return f"[!] Index muss zwischen 1 und {len(recent)} sein"
        
        item = recent[index - 1]
        
        # Kopiere zurueck in Zwischenablage
        if HAS_PYPERCLIP:
            pyperclip.copy(item["content"])
        
        return f"[OK] Kopiert (#{index}):\n{item['content'][:200]}"
    
    def clear_history(self) -> str:
        """Loescht Historie"""
        count = len(self.history)
        self.history = []
        self._save_history()
        return f"[OK] {count} Eintraege aus Historie geloescht"
    
    def search_history(self, query: str) -> str:
        """Durchsucht Historie"""
        query = query.lower()
        matches = [
            item for item in self.history 
            if query in item["content"].lower()
        ]
        
        if not matches:
            return f"[--] Keine Treffer fuer '{query}'"
        
        text = f"{len(matches)} Treffer fuer '{query}':\n\n"
        
        for i, item in enumerate(matches[-5:], 1):
            preview = item["content"][:80].replace("\n", " ")
            text += f"{i}. {preview}...\n"
        
        return text
    
    # ===== SNIPPETS =====
    
    def save_snippet(self, name: str, content: str = None) -> str:
        """Speichert Snippet"""
        if content is None:
            # Aktuellen Clipboard-Inhalt speichern
            if HAS_PYPERCLIP:
                content = pyperclip.paste()
            else:
                return "[!] Kein Inhalt angegeben und pyperclip nicht verfuegbar"
        
        if not content:
            return "[!] Kein Inhalt zum Speichern"
        
        self.snippets[name.lower()] = {
            "content": content,
            "created": datetime.now().isoformat(),
            "usage_count": 0
        }
        
        self._save_snippets()
        return f"[OK] Snippet '{name}' gespeichert ({len(content)} Zeichen)"
    
    def get_snippet(self, name: str, copy: bool = True) -> str:
        """Holt Snippet"""
        name = name.lower()
        
        if name not in self.snippets:
            # Fuzzy-Suche
            matches = [n for n in self.snippets.keys() if name in n]
            if matches:
                name = matches[0]
            else:
                return f"[!] Snippet '{name}' nicht gefunden"
        
        snippet = self.snippets[name]
        content = snippet["content"]
        
        # Usage erhoehen
        snippet["usage_count"] = snippet.get("usage_count", 0) + 1
        self._save_snippets()
        
        # In Zwischenablage
        if copy and HAS_PYPERCLIP:
            pyperclip.copy(content)
            return f"[OK] Snippet '{name}' kopiert"
        
        return content
    
    def list_snippets(self) -> str:
        """Listet alle Snippets"""
        if not self.snippets:
            return "[--] Keine Snippets gespeichert"
        
        text = f"""
GESPEICHERTE SNIPPETS ({len(self.snippets)})
{'='*40}
"""
        
        # Sortiert nach Nutzung
        sorted_snippets = sorted(
            self.snippets.items(),
            key=lambda x: x[1].get("usage_count", 0),
            reverse=True
        )
        
        for name, data in sorted_snippets:
            preview = data["content"][:40].replace("\n", " ")
            usage = data.get("usage_count", 0)
            text += f"\n-> {name} ({usage}x): {preview}..."
        
        return text
    
    def delete_snippet(self, name: str) -> str:
        """Loescht Snippet"""
        name = name.lower()
        
        if name in self.snippets:
            del self.snippets[name]
            self._save_snippets()
            return f"[OK] Snippet '{name}' geloescht"
        
        return f"[!] Snippet '{name}' nicht gefunden"
    
    # ===== MONITORING =====
    
    def start_monitoring(self) -> str:
        """Startet Clipboard-Monitoring"""
        if not HAS_PYPERCLIP:
            return "[!] pyperclip nicht installiert"
        
        if self.monitoring:
            return "[!] Monitoring laeuft bereits"
        
        self.monitoring = True
        self.last_content = pyperclip.paste() or ""
        
        def monitor():
            while self.monitoring:
                try:
                    current = pyperclip.paste() or ""
                    if current != self.last_content and current:
                        self._add_to_history(current)
                        self.last_content = current
                except:
                    pass
                time.sleep(1)
        
        self.monitor_thread = threading.Thread(target=monitor, daemon=True)
        self.monitor_thread.start()
        
        return "[OK] Clipboard-Monitoring gestartet"
    
    def stop_monitoring(self) -> str:
        """Stoppt Monitoring"""
        if not self.monitoring:
            return "[!] Monitoring lief nicht"
        
        self.monitoring = False
        return "[OK] Clipboard-Monitoring gestoppt"
    
    # ===== UTILITIES =====
    
    def analyze_clipboard(self) -> str:
        """Analysiert aktuellen Clipboard-Inhalt"""
        if not HAS_PYPERCLIP:
            return "[!] pyperclip nicht installiert"
        
        content = pyperclip.paste()
        
        if not content:
            return "[--] Zwischenablage ist leer"
        
        # Analyse
        lines = content.count("\n") + 1
        words = len(content.split())
        chars = len(content)
        
        # Typ erkennen
        content_type = "Text"
        if content.startswith("http"):
            content_type = "URL"
        elif "@" in content and "." in content:
            content_type = "Moeglicherweise Email"
        elif content.replace("-", "").replace(" ", "").isdigit():
            content_type = "Nummer"
        elif content.strip().startswith("{") or content.strip().startswith("["):
            content_type = "JSON"
        elif "<" in content and ">" in content:
            content_type = "HTML/XML"
        
        return f"""
CLIPBOARD ANALYSE
{'='*40}

Statistiken:
   - Zeichen: {chars:,}
   - Woerter: {words:,}
   - Zeilen: {lines}

Erkannter Typ: {content_type}

Vorschau:
{content[:200]}{'...' if len(content) > 200 else ''}
"""


# Globale Instanz
_clipboard = None

def get_clipboard() -> ClipboardManager:
    global _clipboard
    if _clipboard is None:
        _clipboard = ClipboardManager()
    return _clipboard


# ===== ENGLISH FUNCTION NAMES (Windows compatible) =====

def copy_text(text: str) -> str:
    return get_clipboard().copy(text)

def paste_text() -> str:
    return get_clipboard().paste()

def clipboard_history(count: int = 10) -> str:
    return get_clipboard().get_history(count)

def clipboard_item(number: int) -> str:
    return get_clipboard().get_history_item(number)

def save_clip(name: str, text: str = None) -> str:
    return get_clipboard().save_snippet(name, text)

def get_clip(name: str) -> str:
    return get_clipboard().get_snippet(name)

def list_clips() -> str:
    return get_clipboard().list_snippets()

def analyze_clip() -> str:
    return get_clipboard().analyze_clipboard()

def clear_clip() -> str:
    return get_clipboard().clear()


# ===== GERMAN ALIASES (backwards compatible) =====

kopiere = copy_text
einfuegen = paste_text
clipboard_historie = clipboard_history
snippet_speichern = save_clip
snippet_holen = get_clip
snippets_liste = list_clips
clipboard_analyse = analyze_clip
clipboard_leeren = clear_clip
