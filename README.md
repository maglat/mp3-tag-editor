# 🎵 MP3 Tag Editor

Eine moderne GUI-Anwendung zum Bearbeiten von ID3-Tags in MP3-Dateien. Unterstützt ID3v1 und ID3v2 Tags sowie Album-Cover-Bilder.

![Python](https://img.shields.io/badge/python-3.8+-blue)
![Tkinter](https://img.shields.io/badge/tkinter-GUI-green)

---

## ✨ Features

- 📝 **Basis-Tags bearbeiten**: Titel, Artist, Album, Genre, Jahr, Track-Nummer, Disc-Nummer
- 🖼️ **Album-Cover verwalten**: Cover-Bilder hinzufügen und entfernen
- 🔧 **Erweiterte Tags**: Benutzerdefinierte TXXX-Tags hinzufügen
- 📊 **Roh-Tags anzeigen**: Alle ID3-Frames ansehen
- 💾 **Backup-Funktion**: Automatische Sicherung beim Speichern
- 🎨 **Dark Mode**: Angenehme dunkle Benutzeroberfläche

---

## 📦 Installation

### Voraussetzungen

```bash
pip install mutagen pillow
```

- **mutagen**: Für MP3-Tag-Manipulation
- **Pillow (PIL)**: Für Bildverarbeitung (Cover-Bilder)

### Von Quelle installieren

```bash
# Repository klonen
git clone https://github.com/maglat/mp3-tag-editor.git
cd mp3-tag-editor

# Abhängigkeiten installieren
pip install -r requirements.txt
```

---

## 🚀 Verwendung

```bash
python mp3_tag_editor.py
```

### GUI-Übersicht

| Tab | Beschreibung |
|-----|-------------|
| 📝 **Basis-Informationen** | Haupt-Tags wie Titel, Artist, Album bearbeiten |
| 🔧 **Erweitert** | Benutzerdefinierte Tags und Roh-Tags anzeigen |
| 🖼️ **Cover-Bild** | Album-Cover hinzufügen oder entfernen |
| ℹ️ **Datei-Info** | Audio-Eigenschaften und Metadaten anzeigen |

---

## 📋 Unterstützte Tags

### ID3v2 Tags
| Frame | Beschreibung |
|-------|-------------|
| TIT2 | Titelname |
| TPE1 | Haupt-Artist |
| TALB | Albumname |
| TPE2 | Album-Artist |
| TCOM | Komponist |
| TCON | Genre |
| TDRC | Jahr |
| TRCK | Track-Nummer |
| TPOS | Disc-Nummer |
| COMM | Kommentar |
| TXXX | Benutzerdefinierte Tags |
| APIC | Angehängtes Bild (Cover) |

---

## 🛠️ Entwicklung

### Struktur

```
mp3-tag-editor/
├── mp3_tag_editor.py    # Hauptanwendung
├── README.md             # Diese Datei
├── requirements.txt      # Abhängigkeiten
└── .gitignore            # Git-Ignore-Datei
```

### Projekt erstellen

```bash
# Neues Repository erstellen
gh repo create mp3-tag-editor --public --description "GUI MP3 Tag Editor"

# Dateien pushen
gh api repos/maglat/mp3-tag-editor/contents -X PUT \
  -f message="Initial commit: Add MP3 Tag Editor" \
  -f content=$(base64 -i mp3_tag_editor.py) \
  -f path=mp3_tag_editor.py
```

---

## 📝 Lizenz

Dieses Projekt steht unter der MIT-Lizenz - see the [LICENSE](LICENSE) file for details.

---

## 🤝 Beitragen

Beiträge sind willkommen! Bitte liest du zunächst die [CONTRIBUTING.md](CONTRIBUTING.md) Richtlinien.

---

## 📧 Kontakt

- **GitHub**: [@maglat](https://github.com/maglat)

---

<p align="center">
  Mit ❤️ erstellt von maglat
</p>
