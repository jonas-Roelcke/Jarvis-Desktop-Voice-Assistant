# 🤖 ULTRON AI v2.0

<div align="center">

```
██╗   ██╗██╗  ████████╗██████╗  ██████╗ ███╗   ██╗
██║   ██║██║  ╚══██╔══╝██╔══██╗██╔═══██╗████╗  ██║
██║   ██║██║     ██║   ██████╔╝██║   ██║██╔██╗ ██║
██║   ██║██║     ██║   ██╔══██╗██║   ██║██║╚██╗██║
╚██████╔╝███████╗██║   ██║  ██║╚██████╔╝██║ ╚████║
 ╚═════╝ ╚══════╝╚═╝   ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═══╝
```

**Advanced Desktop Voice Assistant**

Ein leistungsstarker Sprachassistent mit KI-Integration, Web-Recherche, 
Kalender, Notizen und Finanzverwaltung.

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

</div>

---

## 🌟 Neue Features in v2.0

| Feature | Beschreibung |
|---------|-------------|
| 🧠 **LLM Integration** | Chat mit Claude, GPT oder lokalen LLMs (Ollama) |
| 🔍 **Web Research** | Echtzeit-Recherche mit Perplexity/DuckDuckGo |
| 📅 **Kalender** | Google Calendar + lokale Terminverwaltung |
| 📝 **Notizen** | Wissensdatenbank mit Volltextsuche |
| 💰 **Finanzen** | Portfolio-Tracking, Aktien & Krypto-Kurse |

---

## 📋 Inhaltsverzeichnis

- [Installation](#-installation)
- [Konfiguration](#-konfiguration)
- [Befehle](#-befehle)
- [Module](#-module)
- [API Keys](#-api-keys)
- [Entwicklung](#-entwicklung)

---

## 🚀 Installation

### Voraussetzungen

- Python 3.8 oder höher
- Mikrofon
- Lautsprecher

### Schnellstart

```bash
# Repository klonen
git clone https://github.com/jonas-Roelcke/Jarvis-Desktop-Voice-Assistant.git
cd Jarvis-Desktop-Voice-Assistant/ULTRON

# Dependencies installieren
pip install -r requirements.txt

# ULTRON v2.0 starten
python ultron_v2.py
```

### Windows

```batch
# Oder nutze die Batch-Datei
start.bat
```

### Linux/Mac

```bash
chmod +x start.sh
./start.sh
```

---

## ⚙️ Konfiguration

### Umgebungsvariablen

Erstelle eine `.env` Datei oder setze diese Umgebungsvariablen:

```bash
# KI-Integration (wähle mindestens einen)
ANTHROPIC_API_KEY=sk-ant-...     # Für Claude
OPENAI_API_KEY=sk-...            # Für GPT
# Oder nutze Ollama lokal (kein Key nötig)

# Web-Recherche (optional, aber empfohlen)
PERPLEXITY_API_KEY=pplx-...

# Finanzen (optional)
ALPHA_VANTAGE_API_KEY=...        # Für Aktienkurse
```

### Google Calendar (Optional)

1. Erstelle ein Projekt in der [Google Cloud Console](https://console.cloud.google.com)
2. Aktiviere die Calendar API
3. Erstelle OAuth 2.0 Credentials
4. Speichere `credentials.json` in `~/.ultron/google_credentials.json`

---

## 🎤 Befehle

### 📱 Basics

| Befehl | Beschreibung |
|--------|-------------|
| "Wie spät ist es?" | Aktuelle Uhrzeit |
| "Welcher Tag ist heute?" | Aktuelles Datum |
| "Akku" | Batteriestatus |
| "Helligkeit 50" | Bildschirmhelligkeit setzen |

### 🧠 KI-Chat (NEU!)

| Befehl | Beschreibung |
|--------|-------------|
| "Frag [Frage]" | Stelle der KI eine Frage |
| "Erkläre [Thema]" | Lass dir etwas erklären |
| "Wechsle zu Claude/GPT/Ollama" | KI-Provider wechseln |

### 🔍 Web-Recherche (NEU!)

| Befehl | Beschreibung |
|--------|-------------|
| "Recherchiere [Thema]" | Web-Recherche durchführen |
| "Nachrichten" | Aktuelle News |
| "Tech News" | Tech-Nachrichten |

### 📅 Kalender (NEU!)

| Befehl | Beschreibung |
|--------|-------------|
| "Termine heute" | Heutige Termine |
| "Nächster Termin" | Nächster anstehender Termin |
| "Termin [Titel] morgen um 15 Uhr" | Termin erstellen |

### 📝 Notizen (NEU!)

| Befehl | Beschreibung |
|--------|-------------|
| "Notiz [Text]" | Schnellnotiz erstellen |
| "Suche Notiz [Thema]" | In Notizen suchen |
| "Letzte Notizen" | Letzte Notizen anzeigen |

### 💰 Finanzen (NEU!)

| Befehl | Beschreibung |
|--------|-------------|
| "Aktie AAPL" | Apple Aktienkurs |
| "Bitcoin" | Bitcoin Kurs |
| "Portfolio" | Portfolio-Übersicht |
| "Markt" | Marktübersicht (DAX, S&P 500, etc.) |

### 🌐 Web

| Befehl | Beschreibung |
|--------|-------------|
| "Suche nach [Thema]" | Google Suche |
| "Wikipedia [Thema]" | Wikipedia Suche |
| "YouTube [Video]" | YouTube Video abspielen |
| "Öffne [Website]" | Website öffnen |

---

## 📦 Module

### 🧠 LLM Integration (`modules/llm_integration.py`)

Verbindet ULTRON mit verschiedenen KI-Modellen:

- **Claude (Anthropic)** - Beste Qualität für komplexe Fragen
- **GPT (OpenAI)** - Vielseitig und zuverlässig
- **Ollama** - Lokal, kostenlos, privat

```python
from modules.llm_integration import ask_ai, get_llm_manager

# Einfache Frage
answer = ask_ai("Was ist Python?")

# Provider wechseln
manager = get_llm_manager()
manager.set_provider("claude")  # oder "openai", "ollama"
```

### 🔍 Web Research (`modules/web_research.py`)

Echtzeit-Internet-Recherche:

```python
from modules.web_research import quick_research, get_latest_news

# Recherche
result = quick_research("Neueste KI-Entwicklungen")

# News
news = get_latest_news("tech")
```

### 📅 Kalender (`modules/calendar_integration.py`)

Terminverwaltung mit Google Calendar Support:

```python
from modules.calendar_integration import add_event, get_today_agenda

# Termin erstellen
event = add_event("Meeting", "morgen um 15 Uhr")

# Heutige Termine
agenda = get_today_agenda()
```

### 📝 Notizen (`modules/notes_system.py`)

Lokale Wissensdatenbank:

```python
from modules.notes_system import quick_note, search_notes

# Notiz erstellen
note = quick_note("Wichtige Idee #projekt")

# Suchen
results = search_notes("projekt")
```

### 💰 Finanzen (`modules/finance_tracker.py`)

Portfolio und Marktdaten:

```python
from modules.finance_tracker import get_stock, get_crypto, get_portfolio

# Aktienkurs
apple = get_stock("AAPL")
print(f"Apple: ${apple.price}")

# Krypto
btc = get_crypto("BTC")
print(f"Bitcoin: €{btc['price_eur']}")

# Portfolio
portfolio = get_portfolio()
print(f"Wert: €{portfolio['total_value']}")
```

---

## 🔑 API Keys

| Service | Variable | Kostenlos? | Link |
|---------|----------|-----------|------|
| Anthropic Claude | `ANTHROPIC_API_KEY` | Nein (Pay-per-use) | [console.anthropic.com](https://console.anthropic.com) |
| OpenAI GPT | `OPENAI_API_KEY` | Nein (Pay-per-use) | [platform.openai.com](https://platform.openai.com) |
| Ollama | - | ✅ Ja (Lokal) | [ollama.ai](https://ollama.ai) |
| Perplexity | `PERPLEXITY_API_KEY` | Begrenzt kostenlos | [perplexity.ai](https://perplexity.ai) |
| Alpha Vantage | `ALPHA_VANTAGE_API_KEY` | ✅ Ja (500 req/Tag) | [alphavantage.co](https://alphavantage.co) |

### Ollama (Kostenlose lokale KI)

```bash
# Ollama installieren (Linux/Mac)
curl -fsSL https://ollama.ai/install.sh | sh

# Windows: Download von ollama.ai

# Modell herunterladen
ollama pull llama2

# Server starten
ollama serve
```

---

## 🛠️ Entwicklung

### Projektstruktur

```
ULTRON/
├── ultron.py          # Original v1.0
├── ultron_v2.py       # Neue Version mit allen Features
├── modules/
│   ├── __init__.py
│   ├── llm_integration.py    # KI-Chat
│   ├── web_research.py       # Web-Recherche
│   ├── calendar_integration.py # Kalender
│   ├── notes_system.py       # Notizen
│   ├── finance_tracker.py    # Finanzen
│   ├── automation.py         # System-Automatisierung
│   └── osint.py              # OSINT Tools
├── config.json
├── requirements.txt
├── README.md
├── start.bat          # Windows Starter
└── start.sh           # Linux/Mac Starter
```

### Eigene Module hinzufügen

```python
# modules/mein_modul.py

class MeinFeature:
    def __init__(self):
        pass
    
    def meine_funktion(self, param):
        return f"Ergebnis: {param}"

# Globale Instanz
_instance = None

def get_instance():
    global _instance
    if _instance is None:
        _instance = MeinFeature()
    return _instance
```

---

## 📄 Lizenz

MIT License - siehe [LICENSE](LICENSE)

---

## 🙏 Credits

- Basiert auf [GENESIS by Gamkers](https://github.com/gamkers)
- Entwickelt von Jonas Roelcke
- v2.0 Features: Atticus AI

---

<div align="center">

**Made with ❤️ in Germany**

[⬆️ Nach oben](#-ultron-ai-v20)

</div>
