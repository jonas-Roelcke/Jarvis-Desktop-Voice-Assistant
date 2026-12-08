# 🤖 ULTRON - Dein persönlicher KI-Assistent

```
██╗   ██╗██╗  ████████╗██████╗  ██████╗ ███╗   ██╗
██║   ██║██║  ╚══██╔══╝██╔══██╗██╔═══██╗████╗  ██║
██║   ██║██║     ██║   ██████╔╝██║   ██║██╔██╗ ██║
██║   ██║██║     ██║   ██╔══██╗██║   ██║██║╚██╗██║
╚██████╔╝███████╗██║   ██║  ██║╚██████╔╝██║ ╚████║
 ╚═════╝ ╚══════╝╚═╝   ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═══╝
```

> **Deutsche Version des GENESIS AI Assistant**
> Sprachgesteuert • Intelligent • Mächtig

---

## ⚡ Quick Start

### 1. Python installieren
Lade Python 3.10+ von [python.org](https://www.python.org/downloads/) herunter.

### 2. Repository klonen
```bash
git clone https://github.com/jonas-Roelcke/Jarvis-Desktop-Voice-Assistant.git
cd Jarvis-Desktop-Voice-Assistant
git checkout ultron-version
```

### 3. Pakete installieren
```bash
pip install -r requirements.txt
```

### 4. ULTRON starten
```bash
python ultron_main.py
```

---

## 🎤 Sprachbefehle

### Basics
| Befehl | Funktion |
|--------|----------|
| "Hallo" / "Hi" | Begrüßung |
| "Wie spät ist es?" / "Zeit" | Aktuelle Uhrzeit |
| "Wer bist du?" | ULTRON stellt sich vor |
| "Was kannst du?" | Liste aller Funktionen |

### Musik & Media
| Befehl | Funktion |
|--------|----------|
| "Spiel [Song]" | Spielt Song auf YouTube |
| "YouTube pause" | Pausiert Video |
| "YouTube weiter" | Setzt Video fort |
| "YouTube überspringen" | 10 Sek. vorspulen |

### Suche & Information
| Befehl | Funktion |
|--------|----------|
| "Such [Begriff]" | Google-Suche |
| "Wer ist [Person]?" | Wikipedia-Info |
| "Nachrichten" | Aktuelle News |

### System
| Befehl | Funktion |
|--------|----------|
| "Öffne Chrome" | Startet Chrome |
| "Batterie" / "Akku" | Akkustand |
| "Rechne [Aufgabe]" | Taschenrechner |

### Kommunikation
| Befehl | Funktion |
|--------|----------|
| "WhatsApp Nachricht an [Name]" | Sendet WhatsApp |
| "Anruf [Name]" | WhatsApp Anruf |
| "E-Mail" | E-Mail senden |

### Spaß
| Befehl | Funktion |
|--------|----------|
| "Witz" | Erzählt einen Witz |
| "Würfel" | Würfelt 1-6 |
| "Münze" | Kopf oder Zahl |

### Beenden
| Befehl | Funktion |
|--------|----------|
| "Tschüss" / "Beenden" / "Schlaf" | Beendet ULTRON |

---

## ⚙️ Konfiguration

### E-Mail einrichten (Optional)
Setze Umgebungsvariablen für E-Mail-Funktion:

**Windows (PowerShell):**
```powershell
$env:ULTRON_EMAIL = "deine.email@gmail.com"
$env:ULTRON_EMAIL_PASSWORD = "dein-app-passwort"
```

**Permanent (System-Umgebungsvariablen):**
1. Windows-Suche → "Umgebungsvariablen"
2. "Umgebungsvariablen..." klicken
3. Neue Benutzervariable hinzufügen

> ⚠️ **Wichtig:** Für Gmail benötigst du ein [App-Passwort](https://support.google.com/accounts/answer/185833)

### Sounds hinzufügen (Optional)
Lege MP3-Dateien in diesen Ordner:
```
C:\Users\[DEIN_NAME]\Music\ULTRON\
├── intro.mp3        # Startup-Sound
└── notification.mp3 # Benachrichtigungs-Sound
```

### Bild-Scan vorbereiten
Für Reverse Image Search, lege das Bild hier ab:
```
C:\Users\[DEIN_NAME]\Pictures\ULTRON\scan.jpg
```

---

## 🛠️ Troubleshooting

### "Keine deutsche Stimme gefunden"
1. Windows-Einstellungen → Zeit & Sprache → Sprache
2. "Deutsch (Deutschland)" hinzufügen
3. Sprachpaket vollständig herunterladen
4. PC neu starten

### "Mikrofon funktioniert nicht"
1. Prüfe Mikrofon-Berechtigungen in Windows
2. Teste mit `python -c "import speech_recognition as sr; print(sr.Microphone.list_microphone_names())"`

### "Module not found"
```bash
pip install --upgrade -r requirements.txt
```

### PyAudio Fehler
```bash
pip install pipwin
pipwin install pyaudio
```

---

## 🔮 Geplante Features

- [ ] 🎨 GUI mit rotem ULTRON-Theme
- [ ] 🧠 ChatGPT/Claude Integration für intelligentere Antworten
- [ ] 📱 Telegram Bot Verbindung
- [ ] 🏠 Smart Home Steuerung (Philips Hue, etc.)
- [ ] 📅 Kalender-Integration
- [ ] 🎵 Spotify-Steuerung
- [ ] 🌐 Mehrsprachig (DE/EN umschaltbar)

---

## 📜 Credits

- Basierend auf [GENESIS](https://github.com/gamkers/GENESIS-Advance-AI-Assistant) von Akash
- Modifiziert und eingedeutscht für ULTRON

---

## 📄 Lizenz

MIT License - Frei verwendbar für persönliche Projekte.

---

**Entwickelt mit ❤️ für die deutsche KI-Community**
