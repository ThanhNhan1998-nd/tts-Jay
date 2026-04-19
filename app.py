from flask import Flask, render_template, request, jsonify, send_from_directory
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
# VOICE MAP (FIX EDGE-TTS)
# =========================
VOICE_MAP = {
    "female_north": "vi-VN-HoaiMyNeural",
    "male_north": "vi-VN-NamMinhNeural"
}

# =========================
# HOME
# =========================
@app.route("/")
def index():
    return render_template("index.html")

# =========================
# TTS API (STABLE VERSION)
# =========================
@app.route("/tts", methods=["POST"])
def tts():
    try:
        text = request.form.get("text", "").strip()
        voice_key = request.form.get("voice", "female_north")
        rate = request.form.get("rate", "0")

        if not text:
            return jsonify({"error": "No text"}), 400

        # voice fix
        voice = VOICE_MAP.get(voice_key, "vi-VN-HoaiMyNeural")

        # rate fix (CRITICAL FIX)
        try:
            r = int(rate)
        except:
            r = 0

        r = max(-20, min(20, r))

        # EDGE-TTS REQUIRE + SIGN ALWAYS SAFE
        rate_str = f"+{r}%" if r >= 0 else f"{r}%"

        filename = f"{uuid.uuid4()}.mp3"
        filepath = os.path.join(OUTPUT_DIR, filename)

        async def generate():
            communicate = edge_tts.Communicate(
                text=text,
                voice=voice,
                rate=rate_str
            )
            await communicate.save(filepath)

        asyncio.run(generate())

        return jsonify({
            "audio": f"/audio/{filename}"
        })

    except Exception as e:
        return jsonify({
            "error": str(e)
        }), 500

# =========================
# SERVE AUDIO
# =========================
@app.route("/audio/<filename>")
def audio(filename):
    return send_from_directory(OUTPUT_DIR, filename)

# =========================
# RENDER PORT FIX
# =========================
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)