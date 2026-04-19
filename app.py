from flask import Flask, render_template, request, jsonify, send_file
import edge_tts
import asyncio
import uuid
import os

app = Flask(__name__)

# =========================
# CONFIG
# =========================
OUTPUT_DIR = "audio"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# =========================
# VOICE MAP (SAAS STYLE)
# =========================
VOICES = {
    "female_north": "vi-VN-HoaiMyNeural",
    "male_north": "vi-VN-NamMinhNeural"
}

# =========================
# FORMAT RATE SAFE
# =========================
def format_rate(rate):
    try:
        rate = int(rate)
    except:
        rate = 0

    rate = max(-20, min(20, rate))
    return f"{rate:+d}%"


# =========================
# HOME
# =========================
@app.route("/")
def home():
    return render_template("index.html")


# =========================
# TTS API
# =========================
@app.route("/tts", methods=["POST"])
def tts():
    try:
        text = request.form.get("text", "").strip()
        voice_key = request.form.get("voice", "female_north")
        rate = request.form.get("rate", "0")

        if not text:
            return jsonify({"error": "No text"}), 400

        # map voice
        voice = VOICES.get(voice_key, "vi-VN-HoaiMyNeural")

        filename = f"{uuid.uuid4()}.mp3"
        filepath = os.path.join(OUTPUT_DIR, filename)

        async def run():
            communicate = edge_tts.Communicate(
                text=text,
                voice=voice,
                rate=format_rate(rate)
            )
            await communicate.save(filepath)

        asyncio.run(run())

        return jsonify({
            "audio": f"/audio/{filename}"
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# =========================
# AUDIO FILE
# =========================
@app.route("/audio/<filename>")
def audio(filename):
    return send_file(os.path.join(OUTPUT_DIR, filename), mimetype="audio/mpeg")


# =========================
# RENDER SUPPORT
# =========================
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)