"""
Mini Siri - Voice Assistant
Core brain: processes commands and returns actions/responses
"""

import os
import re
import sys
import datetime
import subprocess
import webbrowser
import platform
import json

# ─── Optional imports (graceful fallback) ──────────────────────────────────────
try:
    import pyttsx3
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False

try:
    import speech_recognition as sr
    STT_AVAILABLE = True
except ImportError:
    STT_AVAILABLE = False

try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False

try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False

OS = platform.system()  # Windows / Darwin / Linux


# ══════════════════════════════════════════════════════════════════════════════
#  TEXT-TO-SPEECH
# ══════════════════════════════════════════════════════════════════════════════

class Speaker:
    def __init__(self):
        self.engine = None
        if TTS_AVAILABLE:
            try:
                self.engine = pyttsx3.init()
                self.engine.setProperty("rate", 175)
                voices = self.engine.getProperty("voices")
                # prefer a female voice if available
                for v in voices:
                    if "female" in v.name.lower() or "zira" in v.name.lower() or "samantha" in v.name.lower():
                        self.engine.setProperty("voice", v.id)
                        break
            except Exception:
                self.engine = None

    def speak(self, text: str):
        print(f"[SIRI] {text}")
        if self.engine:
            try:
                self.engine.say(text)
                self.engine.runAndWait()
            except Exception:
                pass  # silent fallback


# ══════════════════════════════════════════════════════════════════════════════
#  SPEECH-TO-TEXT
# ══════════════════════════════════════════════════════════════════════════════

class Listener:
    def __init__(self):
        self.recognizer = sr.Recognizer() if STT_AVAILABLE else None
        self.mic = None
        if STT_AVAILABLE:
            try:
                self.mic = sr.Microphone()
            except Exception:
                self.mic = None

    def listen(self) -> str:
        if not self.recognizer or not self.mic:
            return input("🎤 Type your command: ").strip()
        print("🎤 Listening...")
        with self.mic as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
            try:
                audio = self.recognizer.listen(source, timeout=8, phrase_time_limit=10)
                text = self.recognizer.recognize_google(audio)
                print(f"[YOU] {text}")
                return text.lower()
            except sr.WaitTimeoutError:
                return ""
            except sr.UnknownValueError:
                return ""
            except sr.RequestError:
                return input("(STT offline) Type: ").strip()


# ══════════════════════════════════════════════════════════════════════════════
#  SYSTEM APPS INTEGRATION
# ══════════════════════════════════════════════════════════════════════════════

def open_app(app_name: str) -> str:
    apps = {
        # Windows
        "notepad":    ("notepad.exe",      None,                   None),
        "calculator": ("calc.exe",         "open -a Calculator",   "gnome-calculator"),
        "paint":      ("mspaint.exe",      None,                   None),
        "explorer":   ("explorer.exe",     "open ~",               "nautilus"),
        "browser":    (None,               None,                   None),   # handled via webbrowser
        "task manager": ("taskmgr.exe",    None,                   "gnome-system-monitor"),
        "spotify":    ("spotify.exe",      "open -a Spotify",      "spotify"),
        "vlc":        ("vlc.exe",          "open -a VLC",          "vlc"),
        "vscode":     ("code",             "code",                 "code"),
        "terminal":   ("cmd.exe",          "open -a Terminal",     "gnome-terminal"),
        "word":       ("winword.exe",      "open -a 'Microsoft Word'", None),
        "excel":      ("excel.exe",        "open -a 'Microsoft Excel'", None),
    }

    name = app_name.lower().strip()
    if name == "browser":
        webbrowser.open("https://www.google.com")
        return "Opening browser."

    if name in apps:
        win_cmd, mac_cmd, linux_cmd = apps[name]
        try:
            if OS == "Windows" and win_cmd:
                subprocess.Popen(win_cmd, shell=True)
            elif OS == "Darwin" and mac_cmd:
                subprocess.Popen(mac_cmd, shell=True)
            elif OS == "Linux" and linux_cmd:
                subprocess.Popen(linux_cmd, shell=True)
            return f"Opening {app_name}."
        except Exception as e:
            return f"Could not open {app_name}: {e}"
    return f"I don't know how to open '{app_name}'."


# ══════════════════════════════════════════════════════════════════════════════
#  COMMAND PROCESSOR
# ══════════════════════════════════════════════════════════════════════════════

class CommandProcessor:

    def process(self, command: str) -> dict:
        """
        Returns dict: { "response": str, "action": str|None, "data": any }
        """
        cmd = command.lower().strip()

        # ── Greetings ──────────────────────────────────────────────────────
        if any(w in cmd for w in ["hello", "hi", "hey", "sup", "what's up"]):
            return self._r("Hey there! How can I help you?")

        # ── Time ───────────────────────────────────────────────────────────
        if re.search(r"\btime\b", cmd):
            now = datetime.datetime.now().strftime("%I:%M %p")
            return self._r(f"The time is {now}.")

        # ── Date ───────────────────────────────────────────────────────────
        if re.search(r"\bdate\b|\btoday\b", cmd):
            today = datetime.datetime.now().strftime("%A, %B %d %Y")
            return self._r(f"Today is {today}.")

        # ── Day of week ────────────────────────────────────────────────────
        if re.search(r"\bday\b", cmd):
            day = datetime.datetime.now().strftime("%A")
            return self._r(f"Today is {day}.")

        # ── Open apps ──────────────────────────────────────────────────────
        m = re.search(r"open\s+(.+)", cmd)
        if m:
            app = m.group(1).strip()
            result = open_app(app)
            return self._r(result, action="open_app")

        # ── Search web ─────────────────────────────────────────────────────
        m = re.search(r"search(?:\s+for)?\s+(.+)|google\s+(.+)", cmd)
        if m:
            query = (m.group(1) or m.group(2)).strip()
            url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
            webbrowser.open(url)
            return self._r(f"Searching for '{query}' on Google.", action="search")

        # ── YouTube ────────────────────────────────────────────────────────
        m = re.search(r"(?:play|youtube)\s+(.+)", cmd)
        if m:
            query = m.group(1).strip()
            url = f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}"
            webbrowser.open(url)
            return self._r(f"Playing '{query}' on YouTube.", action="youtube")

        # ── Wikipedia ──────────────────────────────────────────────────────
        m = re.search(r"(?:wikipedia|wiki|who is|what is)\s+(.+)", cmd)
        if m:
            query = m.group(1).strip()
            url = f"https://en.wikipedia.org/wiki/{query.replace(' ', '_')}"
            webbrowser.open(url)
            return self._r(f"Opening Wikipedia for '{query}'.", action="wikipedia")

        # ── Battery ────────────────────────────────────────────────────────
        if re.search(r"battery", cmd):
            if PSUTIL_AVAILABLE:
                batt = psutil.sensors_battery()
                if batt:
                    pct = int(batt.percent)
                    status = "charging" if batt.power_plugged else "not charging"
                    return self._r(f"Battery is at {pct}%, {status}.")
            return self._r("Battery info not available.")

        # ── CPU / RAM ──────────────────────────────────────────────────────
        if re.search(r"cpu|processor", cmd):
            if PSUTIL_AVAILABLE:
                usage = psutil.cpu_percent(interval=1)
                return self._r(f"CPU usage is {usage}%.")
            return self._r("CPU info not available.")

        if re.search(r"ram|memory", cmd):
            if PSUTIL_AVAILABLE:
                mem = psutil.virtual_memory()
                used = round(mem.used / (1024**3), 1)
                total = round(mem.total / (1024**3), 1)
                return self._r(f"RAM usage: {used} GB of {total} GB used.")
            return self._r("Memory info not available.")

        # ── Weather ────────────────────────────────────────────────────────
        m = re.search(r"weather(?:\s+in\s+(.+))?", cmd)
        if m:
            city = (m.group(1) or "your city").strip()
            url = f"https://wttr.in/{city.replace(' ', '+')}"
            webbrowser.open(url)
            return self._r(f"Opening weather for {city}.", action="weather")

        # ── Screenshot ─────────────────────────────────────────────────────
        if re.search(r"screenshot", cmd):
            try:
                if OS == "Windows":
                    subprocess.Popen(["snippingtool"], shell=True)
                    return self._r("Opening Snipping Tool for screenshot.")
                elif OS == "Darwin":
                    subprocess.Popen(["screencapture", "-i", "screenshot.png"])
                    return self._r("Taking interactive screenshot.")
                else:
                    subprocess.Popen(["gnome-screenshot", "-i"])
                    return self._r("Opening screenshot tool.")
            except Exception:
                return self._r("Could not take screenshot.")

        # ── Volume ─────────────────────────────────────────────────────────
        if re.search(r"volume up|increase volume", cmd):
            if OS == "Windows":
                subprocess.Popen(["nircmd.exe", "changesysvolume", "5000"], shell=True)
            return self._r("Turning volume up.")

        if re.search(r"volume down|decrease volume|lower volume", cmd):
            if OS == "Windows":
                subprocess.Popen(["nircmd.exe", "changesysvolume", "-5000"], shell=True)
            return self._r("Turning volume down.")

        if re.search(r"mute", cmd):
            if OS == "Windows":
                subprocess.Popen(["nircmd.exe", "mutesysvolume", "1"], shell=True)
            return self._r("Muted.")

        # ── Shutdown / Restart ─────────────────────────────────────────────
        if re.search(r"shutdown|shut down|power off", cmd):
            return self._r("Shutdown cancelled for safety. Run manually if needed.", action="shutdown_blocked")

        if re.search(r"restart|reboot", cmd):
            return self._r("Restart cancelled for safety. Run manually if needed.", action="restart_blocked")

        # ── Jokes ──────────────────────────────────────────────────────────
        if re.search(r"joke|funny|laugh", cmd):
            jokes = [
                "Why do programmers prefer dark mode? Because light attracts bugs!",
                "I told my computer I needed a break. Now it won't stop sending me Kit-Kat ads.",
                "Why was the JavaScript developer sad? Because he didn't know how to 'null' his feelings.",
                "A SQL query walks into a bar, walks up to two tables and asks: Can I join you?",
            ]
            import random
            return self._r(random.choice(jokes))

        # ── Math ───────────────────────────────────────────────────────────
        m = re.search(r"(?:calculate|compute|what(?:'s| is))\s+([\d\s\+\-\*\/\.\(\)]+)", cmd)
        if m:
            expr = m.group(1).strip()
            try:
                result = eval(expr)  # safe for simple math
                return self._r(f"{expr} = {result}")
            except Exception:
                return self._r("I couldn't compute that.")

        # ── IP Address ─────────────────────────────────────────────────────
        if re.search(r"ip address|my ip", cmd):
            try:
                import socket
                ip = socket.gethostbyname(socket.gethostname())
                return self._r(f"Your local IP is {ip}.")
            except Exception:
                return self._r("Could not fetch IP address.")

        # ── Goodbye ────────────────────────────────────────────────────────
        if any(w in cmd for w in ["bye", "goodbye", "quit", "exit", "stop", "see you"]):
            return self._r("Goodbye! Have a great day!", action="exit")

        # ── Fallback ───────────────────────────────────────────────────────
        return self._r(f"I heard '{command}', but I'm not sure how to help with that. Try: time, date, open notepad, search, play music, battery, joke...")

    def _r(self, response: str, action: str = None, data=None) -> dict:
        return {"response": response, "action": action, "data": data}


# ══════════════════════════════════════════════════════════════════════════════
#  MAIN LOOP (CLI mode)
# ══════════════════════════════════════════════════════════════════════════════

def run_cli():
    speaker = Speaker()
    listener = Listener()
    processor = CommandProcessor()

    speaker.speak("Mini Siri is online. How can I help you?")

    while True:
        command = listener.listen()
        if not command:
            continue
        result = processor.process(command)
        speaker.speak(result["response"])
        if result.get("action") == "exit":
            break


if __name__ == "__main__":
    run_cli()
