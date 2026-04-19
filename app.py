@app.route("/tts", methods=["POST"])
def tts():
    try:
        text = request.form.get("text", "").strip()
        voice_key = request.form.get("voice", "female_north")
        rate = request.form.get("rate", "0")

        if not text:
            return jsonify({"error": "No text"}), 400

        if len(text) > 500:
            return jsonify({"error": "Text too long (max 500 chars)"}), 400

        voice_map = {
            "female_north": "vi-VN-HoaiMyNeural",
            "male_north": "vi-VN-NamMinhNeural"
        }

        voice = voice_map.get(voice_key, "vi-VN-HoaiMyNeural")

        try:
            r = int(rate)
        except:
            r = 0

        r = max(-20, min(20, r))
        rate_str = f"+{r}%" if r >= 0 else f"{r}%"

        filename = f"{uuid.uuid4()}.mp3"
        filepath = os.path.join(OUTPUT_DIR, filename)

        async def run():
            communicate = edge_tts.Communicate(
                text=text,
                voice=voice,
                rate=rate_str
            )
            await communicate.save(filepath)

        # =========================
        # FIX RENDER SAFE LOOP
        # =========================
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(run())
        loop.close()

        return jsonify({
            "audio": f"/audio/{filename}"
        })

    except Exception as e:
        print("ERROR:", e)
        return jsonify({"error": str(e)}), 500