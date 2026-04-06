"""Flask web app: search Pexels by location and classify images."""

import json
import re
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

from detector import detect
from pexels_client import PexelsClient, extract_photos

load_dotenv()

app = Flask(__name__)
CACHE_DIR = Path("cache")
CACHE_DIR.mkdir(exist_ok=True)

_pexels = PexelsClient()


def _cache_path(query: str) -> Path:
    slug = re.sub(r"[^a-z0-9]+", "-", query.lower().strip()).strip("-")
    return CACHE_DIR / f"{slug}.json"


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/search")
def api_search():
    query = request.args.get("q", "").strip()
    if not query:
        return jsonify({"error": "Query is required"}), 400

    cache_path = _cache_path(query)
    if cache_path.exists():
        data = json.loads(cache_path.read_text())
        data["from_cache"] = True
        return jsonify(data)

    raw = _pexels.search_photos(query=query, orientation="landscape", per_page=4)
    photos = extract_photos(raw)

    results = []
    for photo in photos:
        detection = detect(photo)
        results.append({
            "id": photo["id"],
            "url": photo["url"],
            "src": photo["src"],
            "alt": photo["alt"],
            "photographer": photo["photographer"],
            "avg_color": photo["avg_color"],
            "is_nature_landscape": detection["is_nature_landscape"],
            "confidence": detection["confidence"],
            "signals": detection["signals"],
        })

    data = {
        "query": query,
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "photos": results,
    }
    cache_path.write_text(json.dumps(data, indent=2))
    data["from_cache"] = False
    return jsonify(data)


if __name__ == "__main__":
    app.run(debug=True)
