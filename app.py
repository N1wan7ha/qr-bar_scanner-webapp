import os
import sys
import tempfile
from pathlib import Path

from flask import Flask, jsonify, render_template, request

# Allow importing qrscannerad.py from the workspace root when running this file
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from qrscannerad import read_codes


def create_app() -> Flask:
    app = Flask(__name__)

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.post("/api/decode")
    def api_decode():
        if "image" not in request.files:
            return jsonify({"error": "Missing file field: image"}), 400

        file = request.files["image"]
        if not file or not file.filename:
            return jsonify({"error": "No file selected"}), 400

        # Save to a temporary file so OpenCV can read it
        suffix = os.path.splitext(file.filename)[1].lower() or ".png"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp_path = tmp.name
            file.save(tmp_path)

        try:
            results = read_codes(tmp_path)
            return jsonify({"results": results})
        finally:
            try:
                os.remove(tmp_path)
            except OSError:
                pass

    return app


if __name__ == "__main__":
    app = create_app()
    # Use debug=True for local development
    app.run(host="127.0.0.1", port=5000, debug=True)
