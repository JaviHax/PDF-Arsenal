#!/usr/bin/env python3
"""
PDF Arsenal - Web Application
Flask-based UI for generating PDF penetration testing payloads.
"""
import os
import io
import sys
import subprocess

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import (Flask, render_template, request, send_file,
                   send_from_directory, jsonify, redirect, url_for)
from pdf_engine import generate_all, create_zip, CATEGORIES, get_catalog

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)


@app.route("/")
def index():
    return render_template("index.html", categories=CATEGORIES)


@app.route("/catalog")
def catalog():
    cat = get_catalog()
    result = {}
    for cat_id, info in cat.items():
        result[cat_id] = {
            "label": info["label"],
            "desc": info["desc"],
            "color": info["color"],
            "payloads": {
                fn: {k: v for k, v in p.items()}
                for fn, p in info["payloads"].items()
            },
        }
    return jsonify(result)


@app.route("/validate-dir", methods=["POST"])
def validate_dir():
    """Check if a directory path exists or can be created."""
    path = request.json.get("path", "").strip()
    if not path:
        return jsonify({"valid": False, "reason": "Path is empty"})
    if not os.path.isabs(path):
        return jsonify({"valid": False, "reason": "Path must be absolute (start with /)"})
    if os.path.isdir(path):
        return jsonify({"valid": True, "exists": True, "resolved": os.path.realpath(path)})
    parent = os.path.dirname(path)
    if os.path.isdir(parent):
        return jsonify({"valid": True, "exists": False, "resolved": os.path.realpath(path),
                         "note": "Directory will be created"})
    return jsonify({"valid": False, "reason": f"Parent directory does not exist: {parent}"})


@app.route("/generate", methods=["POST"])
def generate():
    collaborator = request.form.get("collaborator", "").strip()
    redirect_url = request.form.get("redirect_url", "").strip()
    company = request.form.get("company", "").strip()
    alert_text = request.form.get("alert_text", "").strip()
    output_dir = request.form.get("output_dir", "").strip()

    if not output_dir:
        return jsonify({"success": False, "error": "Output directory is required"}), 400
    if not os.path.isabs(output_dir):
        return jsonify({"success": False, "error": "Output directory must be an absolute path"}), 400

    selected_payloads = request.form.getlist("selected_payloads")

    logo_data = None
    logo_file = request.files.get("logo")
    if logo_file and logo_file.filename:
        logo_data = logo_file.read()
        logo_path = os.path.join(UPLOAD_DIR, "logo_latest")
        with open(logo_path, "wb") as f:
            f.write(logo_data)

    config = {
        "collaborator": collaborator,
        "redirect_url": redirect_url,
        "company": company,
        "alert_text": alert_text,
        "selected_payloads": selected_payloads if selected_payloads else None,
        "logo_data": logo_data,
        "output_dir": output_dir,
    }

    results = generate_all(config)

    grouped = {}
    for filename, info in sorted(results.items()):
        cat = info["category"]
        if cat not in grouped:
            grouped[cat] = []
        grouped[cat].append({
            "filename": filename,
            "desc": info["desc"],
            "size": info["size"],
        })

    return jsonify({
        "success": True,
        "total": len(results),
        "output_dir": os.path.realpath(output_dir),
        "grouped": grouped,
    })


@app.route("/download-zip", methods=["POST"])
def download_zip():
    collaborator = request.form.get("collaborator", "").strip()
    redirect_url = request.form.get("redirect_url", "").strip()
    company = request.form.get("company", "").strip()
    alert_text = request.form.get("alert_text", "").strip()
    output_dir = request.form.get("output_dir", "").strip()
    if not output_dir or not os.path.isabs(output_dir):
        return jsonify({"error": "Output directory must be an absolute path"}), 400

    selected_payloads = request.form.getlist("selected_payloads")

    config = {
        "collaborator": collaborator,
        "redirect_url": redirect_url,
        "company": company,
        "alert_text": alert_text,
        "selected_payloads": selected_payloads if selected_payloads else None,
        "logo_data": None,
        "output_dir": output_dir,
    }

    logo_path = os.path.join(UPLOAD_DIR, "logo_latest")
    if os.path.exists(logo_path):
        with open(logo_path, "rb") as f:
            config["logo_data"] = f.read()

    results = generate_all(config)
    zip_buf = create_zip(results, output_dir)

    slug = company.replace(" ", "_").lower() if company else "engagement"
    return send_file(
        zip_buf,
        mimetype="application/zip",
        as_attachment=True,
        download_name=f"pdf_arsenal_{slug}.zip",
    )


@app.route("/download/<path:filename>")
def download_file(filename):
    output_dir = request.args.get("dir", "")
    if not output_dir or not os.path.isabs(output_dir):
        return "Bad output dir", 400
    return send_from_directory(output_dir, filename, as_attachment=True)


@app.route("/open-folder")
def open_folder():
    folder = request.args.get("dir", "")
    if not folder or not os.path.isdir(folder):
        return jsonify({"error": "Directory not found"}), 404
    try:
        subprocess.Popen(["xdg-open", folder])
    except FileNotFoundError:
        try:
            subprocess.Popen(["open", folder])
        except FileNotFoundError:
            return jsonify({"error": "No file manager found"}), 500
    return jsonify({"success": True, "opened": folder})


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
    debug = os.environ.get("PDF_ARSENAL_DEBUG", "").lower() in ("1", "true", "yes", "on")
    print(f"\n  PDF Arsenal running on http://127.0.0.1:{port}"
          f"{' (debug mode)' if debug else ''}\n")
    app.run(host="127.0.0.1", port=port, debug=debug)
