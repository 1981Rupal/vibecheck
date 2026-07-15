import os
from dotenv import load_dotenv
load_dotenv(override=True)

from flask import Flask, request, jsonify
from flask_cors import CORS
from scraper import scrape_github
from analyzer import analyze
from roaster import generate_roast

app = Flask(__name__)
CORS(app)

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "message": "VibeCheck is alive 🔥"})

@app.route("/test", methods=["GET"])
def test():
    return jsonify({"ok": True})

@app.route("/vibecheck", methods=["GET"])
def vibecheck():
    username = request.args.get("username", "").strip()
    mode = request.args.get("mode", "balanced").strip()

    if not username:
        return jsonify({"error": "username is required"}), 400

    if mode not in ["brutal", "hype", "balanced"]:
        mode = "balanced"

    raw = scrape_github(username)
    if "error" in raw:
        return jsonify({"error": raw["error"]}), 404

    analysis = analyze(raw)

    try:
        roast = generate_roast(analysis, mode=mode)
    except Exception as e:
        return jsonify({"error": f"Roast generation failed: {str(e)}"}), 500

    return jsonify({
        "username": username,
        "analysis": analysis,
        "roast": roast,
    })

if __name__ == "__main__":
    print(app.url_map)
    app.run(debug=False, port=5000)