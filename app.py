"""
app.py - Main Flask Application for AI Cartoonification Web App
"""

import os
import uuid
from flask import Flask, render_template, request, jsonify, send_from_directory, url_for
from werkzeug.utils import secure_filename
from utils import allowed_file, get_file_size_mb
from model import cartoonify_image

app = Flask(__name__)

# ── Configuration ────────────────────────────────────────────────────────────
BASE_DIR       = os.path.abspath(os.path.dirname(__file__))
UPLOAD_FOLDER  = os.path.join(BASE_DIR, "uploads")
ALLOWED_EXTS   = {"png", "jpg", "jpeg", "webp", "bmp"}
MAX_MB         = 10

app.config["UPLOAD_FOLDER"]    = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = MAX_MB * 1024 * 1024
app.secret_key = os.environ.get("SECRET_KEY", "cartoonify-secret-key-2024")

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# ── Routes ───────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    """Landing / upload page."""
    return render_template("index.html")


@app.route("/cartoonify", methods=["POST"])
def cartoonify():
    """Receive uploaded image, cartoonify it, return result page."""
    # ── Validate file presence ────────────────────────────────────────────
    if "image" not in request.files:
        return jsonify({"error": "No file field named 'image' in the request."}), 400

    file = request.files["image"]

    if file.filename == "":
        return jsonify({"error": "No file selected."}), 400

    if not allowed_file(file.filename, ALLOWED_EXTS):
        return jsonify({
            "error": f"Unsupported file type. Allowed: {', '.join(ALLOWED_EXTS)}"
        }), 400

    # ── Save original ─────────────────────────────────────────────────────
    uid            = uuid.uuid4().hex[:10]
    ext            = secure_filename(file.filename).rsplit(".", 1)[-1].lower()
    original_name  = f"original_{uid}.{ext}"
    cartoon_name   = f"cartoon_{uid}.{ext}"

    original_path  = os.path.join(UPLOAD_FOLDER, original_name)
    cartoon_path   = os.path.join(UPLOAD_FOLDER, cartoon_name)

    file.save(original_path)

    # ── Validate size after save ──────────────────────────────────────────
    size_mb = get_file_size_mb(original_path)
    if size_mb > MAX_MB:
        os.remove(original_path)
        return jsonify({"error": f"File too large ({size_mb:.1f} MB). Max {MAX_MB} MB."}), 400

    # ── Cartoonify ────────────────────────────────────────────────────────
    style  = request.form.get("style", "classic")
    success, message = cartoonify_image(original_path, cartoon_path, style=style)

    if not success:
        if os.path.exists(original_path):
            os.remove(original_path)
        return jsonify({"error": message}), 500

    # ── Return result page ────────────────────────────────────────────────
    return render_template(
        "result.html",
        original_url = url_for("serve_upload", filename=original_name),
        cartoon_url  = url_for("serve_upload", filename=cartoon_name),
        cartoon_name = cartoon_name,
        style        = style.capitalize(),
    )


@app.route("/uploads/<path:filename>")
def serve_upload(filename):
    """Serve files from the uploads directory."""
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)


@app.route("/download/<path:filename>")
def download(filename):
    """Force-download a cartoon image."""
    return send_from_directory(
        app.config["UPLOAD_FOLDER"],
        filename,
        as_attachment=True,
        download_name=f"cartoon_{filename}",
    )


# ── Error Handlers ────────────────────────────────────────────────────────────

@app.errorhandler(413)
def too_large(_):
    return jsonify({"error": f"File exceeds the {MAX_MB} MB limit."}), 413


@app.errorhandler(404)
def not_found(_):
    return render_template("index.html"), 404


# ── Entry Point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    port  = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "true").lower() == "true"
    print(f"🎨  Cartoonify App running at http://127.0.0.1:{port}")
    app.run(host="0.0.0.0", port=port, debug=debug)
