"""
Mini Siri - Web Interface Server
Run: python app.py  →  open http://localhost:5000
"""

from flask import Flask, render_template, request, jsonify
import json
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))
from assistant import CommandProcessor, Speaker, TTS_AVAILABLE, STT_AVAILABLE

app = Flask(__name__)
processor = CommandProcessor()
speaker = Speaker()


@app.route("/")
def index():
    return render_template("index.html",
                           tts=TTS_AVAILABLE,
                           stt=STT_AVAILABLE)


@app.route("/command", methods=["POST"])
def handle_command():
    data = request.get_json()
    command = data.get("command", "").strip()
    if not command:
        return jsonify({"response": "I didn't catch that.", "action": None})

    result = processor.process(command)

    # Speak in background if TTS available
    try:
        speaker.speak(result["response"])
    except Exception:
        pass

    return jsonify(result)


@app.route("/status")
def status():
    return jsonify({
        "tts": TTS_AVAILABLE,
        "stt": STT_AVAILABLE,
        "os": __import__("platform").system()
    })


if __name__ == "__main__":
    print("\n🎤 Mini Siri Web Interface")
    print("=" * 40)
    print("Open your browser at: http://localhost:5000")
    print("Press Ctrl+C to stop\n")
    app.run(debug=False, port=5000)
