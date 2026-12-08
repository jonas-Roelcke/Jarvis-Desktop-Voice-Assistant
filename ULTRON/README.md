# 🤖 ULTRON AI Assistant v2.0

```
██╗   ██╗██╗  ████████╗██████╗  ██████╗ ███╗   ██╗
██║   ██║██║  ╚══██╔══╝██╔══██╗██╔═══██╗████╗  ██║
██║   ██║██║     ██║   ██████╔╝██║   ██║██╔██╗ ██║
██║   ██║██║     ██║   ██╔══██╗██║   ██║██║╚██╗██║
╚██████╔╝███████╗██║   ██║  ██║╚██████╔╝██║ ╚████║
 ╚═════╝ ╚══════╝╚═╝   ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═══╝
```

> **Dein persönlicher AI-Assistent mit Sprach- UND Textsteuerung!**  
> Wie JARVIS aus Iron Man, nur auf Deutsch 🇩🇪

---

# 🚀 DOWNLOAD & START

## ⚡ Schnellster Weg (3 Klicks!)

### 1️⃣ Download
**[📥 KLICK HIER ZUM DOWNLOAD](https://github.com/jonas-Roelcke/Jarvis-Desktop-Voice-Assistant/archive/refs/heads/ultron.zip)**

### 2️⃣ Entpacken
ZIP-Datei entpacken → In den `ULTRON` Ordner gehen

### 3️⃣ Starten

**Windows:**
```
Doppelklick auf: install_and_start.bat
```

**Mac/Linux:**
```bash
cd ULTRON
pip install -r requirements.txt
python ultron_v2.py
```

---

## 🎮 Text-Modus (Kein Mikrofon nötig!)

Beim Start siehst du:
```
╔══════════════════════════════════════╗
║   Wie möchtest du kommunizieren?     ║
║                                      ║
║   [1] 🎤 Sprache (Mikrofon)          ║
║   [2] ⌨️  Text (Tastatur)            ║
╚══════════════════════════════════════╝
```

**Tippe `2` + Enter** → Dann kannst du einfach schreiben!

```
Du: hallo
🤖 ULTRON: Hallo! Wie kann ich dir helfen?

Du: wie spät ist es
🤖 ULTRON: Es ist 14:32 Uhr.

Du: erzähl einen witz
🤖 ULTRON: Warum können Geister nicht lügen? Man sieht durch sie durch! 👻
```

---

# 📋 Alle Befehle

## 💬 Basis
| Du schreibst | ULTRON macht |
|-------------|--------------|
| `hallo` | Begrüßt dich |
| `wie spät ist es` | Sagt die Uhrzeit |
| `welches datum` | Sagt das Datum |
| `erzähl einen witz` | Witz 😄 |
| `hilfe` | Zeigt alle Befehle |
| `beenden` | ULTRON schließen |

## 🌐 Internet
| Befehl | Was passiert |
|--------|-------------|
| `suche nach katzen` | Google-Suche |
| `youtube lofi musik` | YouTube öffnen |
| `wikipedia albert einstein` | Wikipedia lesen |
| `nachrichten` | Aktuelle News |

## 🧠 KI-Chat (braucht API Key)
| Befehl | Was passiert |
|--------|-------------|
| `frag was ist python` | Fragt Claude/GPT |
| `erkläre quantenphysik` | Ausführliche Erklärung |
| `recherche bitcoin news` | Web-Recherche |

## 📅 Termine & Notizen
| Befehl | Was passiert |
|--------|-------------|
| `neue notiz einkaufen` | Speichert Notiz |
| `zeige notizen` | Alle Notizen |
| `timer 5 minuten` | Startet Timer |
| `termine heute` | Kalender |

## 💰 Finanzen
| Befehl | Was passiert |
|--------|-------------|
| `aktienkurs tesla` | Tesla Kurs |
| `bitcoin preis` | BTC Preis |
| `portfolio` | Dein Portfolio |

## 🏠 Smart Home & System
| Befehl | Was passiert |
|--------|-------------|
| `licht an` | Philips Hue |
| `helligkeit 50` | Bildschirm dimmen |
| `öffne chrome` | Chrome starten |
| `spotify play` | Musik abspielen |

---

# ⚙️ Einrichtung (Optional)

## Ohne API Keys funktioniert:
✅ Alle Basis-Befehle  
✅ Google, YouTube, Wikipedia  
✅ Notizen & Timer  
✅ System-Steuerung  

## Mit API Keys zusätzlich:
🧠 KI-Gespräche → [Anthropic](https://console.anthropic.com) oder [OpenAI](https://platform.openai.com)  
🔍 Web-Recherche → [Perplexity](https://perplexity.ai)  
📅 Google Kalender → [Google Cloud](https://console.cloud.google.com)  

### API Keys eintragen:

Öffne `config.json`:
```json
{
  "api_keys": {
    "anthropic": "sk-ant-dein-key-hier",
    "openai": "sk-dein-key-hier",
    "perplexity": "pplx-dein-key-hier"
  }
}
```

### Oder Umgebungsvariablen:
```bash
export ANTHROPIC_API_KEY=sk-ant-...
export OPENAI_API_KEY=sk-...
```

### 🆓 Kostenlose lokale KI mit Ollama:
```bash
# Installieren
curl -fsSL https://ollama.ai/install.sh | sh

# Modell laden
ollama pull llama2

# ULTRON nutzt automatisch Ollama wenn kein API Key da ist!
```

---

# 🔧 Probleme?

| Problem | Lösung |
|---------|--------|
| **"Python nicht gefunden"** | [Python downloaden](https://python.org) - ✅ "Add to PATH" ankreuzen! |
| **"Module not found"** | `pip install -r requirements.txt` |
| **Mikrofon geht nicht** | Wähle Option 2 (Text) |
| **Anderer Fehler** | [Issue erstellen](https://github.com/jonas-Roelcke/Jarvis-Desktop-Voice-Assistant/issues) |

---

# 📂 Dateien

```
ULTRON/
├── 🚀 ultron_v2.py              ← HIER STARTEN!
├── 📋 requirements.txt          ← Pakete
├── ⚙️ config.json               ← Einstellungen
│
└── modules/
    ├── 🧠 llm_integration.py    ← KI (Claude/GPT)
    ├── 🔍 web_research.py       ← Internet-Recherche
    ├── 📅 calendar_integration.py ← Termine
    ├── 📝 notes_system.py       ← Notizen
    ├── 💰 finance_tracker.py    ← Aktien/Krypto
    ├── ✉️ email_manager.py      ← E-Mails
    ├── 🏠 smart_home.py         ← Philips Hue
    ├── 🎵 spotify_control.py    ← Musik
    ├── ⚙️ system_control.py     ← System
    ├── 🌤️ weather.py           ← Wetter
    ├── 🌍 translator.py         ← Übersetzer
    ├── ⏰ reminder.py           ← Timer/Alarm
    └── 📋 clipboard_manager.py  ← Zwischenablage
```

---

# 🎬 Demo

```
$ python ultron_v2.py

╔═══════════════════════════════════════╗
║        🤖 ULTRON AI v2.0              ║
╚═══════════════════════════════════════╝

Kommunikationsmodus:
[1] 🎤 Sprache
[2] ⌨️ Text
> 2

✅ Text-Modus aktiviert!
Schreibe einen Befehl (oder "hilfe"):

Du: hallo ultron
🤖: Hallo! Ich bin ULTRON, dein persönlicher Assistent. 
    Was kann ich für dich tun?

Du: suche nach wetter berlin
🤖: Öffne Google-Suche für "wetter berlin"...

Du: neue notiz milch kaufen
🤖: ✅ Notiz gespeichert: "milch kaufen"

Du: beenden
🤖: Auf Wiedersehen! 👋
```

---

# 🌟 Credits

- **Original**: [GENESIS by Gamkers](https://github.com/gamkers)
- **v2.0 Features**: Atticus AI
- **Erstellt von**: Jonas Roelcke

---

<div align="center">

## ⭐ Gefällt dir ULTRON? Gib einen Stern! ⭐

[![Download](https://img.shields.io/badge/📥_Download-ZIP-blue?style=for-the-badge)](https://github.com/jonas-Roelcke/Jarvis-Desktop-Voice-Assistant/archive/refs/heads/ultron.zip)
[![Issues](https://img.shields.io/badge/🐛_Bug_melden-Issues-red?style=for-the-badge)](https://github.com/jonas-Roelcke/Jarvis-Desktop-Voice-Assistant/issues)

**Made with ❤️ in Germany 🇩🇪**

</div>
