# 🎙️ Mini Siri — Personal Voice Assistant

A fully functional voice assistant with a beautiful web UI, speech-to-text,
text-to-speech, and system app integration.

---

## 📁 Project Structure

```
mini-siri/
├── assistant.py        ← Core brain (commands, TTS, STT)
├── app.py              ← Flask web server
├── requirements.txt    ← Python dependencies
├── templates/
│   └── index.html      ← Beautiful web UI
└── README.md
```

---

## 🚀 Step-by-Step Setup

### Step 1 — Prerequisites
Make sure you have:
- Python 3.8 or higher
- pip (comes with Python)
- A microphone (for voice input)

Check Python version:
```bash
python --version
```

---

### Step 2 — Create a Virtual Environment
```bash
cd mini-siri
python -m venv venv
```

Activate it:
- **Windows:**  `venv\Scripts\activate`
- **Mac/Linux:** `source venv/bin/activate`

---

### Step 3 — Install Dependencies

#### Main packages:
```bash
pip install flask SpeechRecognition pyttsx3 psutil requests
```

#### PyAudio (needed for microphone):

**Windows:**
```bash
pip install pyaudio
```
If that fails, download the .whl from:
https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio
Then: `pip install PyAudio‑0.2.11‑cp311‑cp311‑win_amd64.whl`

**Mac:**
```bash
brew install portaudio
pip install pyaudio
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get install python3-pyaudio portaudio19-dev
pip install pyaudio
```

---

### Step 4 — Run the Web Interface (Recommended)
```bash
python app.py
```
Then open your browser at: **http://localhost:5000**

---

### Step 5 (Optional) — Run CLI Mode (Terminal Only)
```bash
python assistant.py
```
Speak into your microphone when prompted.

---

## 🎤 Supported Voice Commands

| Command | Action |
|--------|--------|
| `what time is it` | Tells current time |
| `what is today's date` | Tells current date |
| `open notepad` | Opens Notepad (Windows) |
| `open calculator` | Opens Calculator |
| `open browser` | Opens default browser |
| `open vscode` | Opens VS Code |
| `search for Python tutorials` | Google search |
| `play lo-fi music` | YouTube search |
| `what is machine learning` | Opens Wikipedia |
| `battery status` | Shows battery % |
| `cpu usage` | Shows CPU % |
| `ram usage` | Shows RAM usage |
| `weather in Mumbai` | Opens weather |
| `screenshot` | Opens snipping tool |
| `volume up / down` | Adjusts volume |
| `tell me a joke` | Random dev joke |
| `calculate 25 * 4` | Math calculation |
| `my ip address` | Shows local IP |
| `bye / exit` | Closes assistant |

---

## 🖥️ System Apps Integration

The assistant can open these apps based on your OS:

| App | Windows | Mac | Linux |
|-----|---------|-----|-------|
| Notepad | ✅ | ❌ | ❌ |
| Calculator | ✅ | ✅ | ✅ |
| Browser | ✅ | ✅ | ✅ |
| VS Code | ✅ | ✅ | ✅ |
| Terminal | ✅ | ✅ | ✅ |
| Spotify | ✅ | ✅ | ✅ |
| VLC | ✅ | ✅ | ✅ |
| Word/Excel | ✅ | ✅ | ❌ |
| Task Manager | ✅ | ❌ | ✅ |

---

## 🔧 Troubleshooting

**PyAudio install fails?**
→ Use the web UI — it uses the browser's built-in speech recognition, no PyAudio needed!

**TTS not working?**
→ On Linux: `sudo apt-get install espeak`

**"Module not found" error?**
→ Make sure your venv is activated before running

**App won't start?**
→ Try `python -m flask run` in the mini-siri folder

---

## 🌟 Bonus Features
- 🌐 **Web UI** works even without PyAudio (uses browser STT)
- 🔊 **Browser TTS** speaks responses without pyttsx3
- 📱 Mobile-friendly interface
- ⚡ Instant quick-command buttons
- 🎨 Animated waveform orb
