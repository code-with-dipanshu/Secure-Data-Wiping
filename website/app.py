# website/app.py
import json
from pathlib import Path
from flask import Flask, render_template, request, jsonify

BASE = Path(__file__).resolve().parent.parent
CERTS_DIR = BASE / "certificates"

app = Flask(__name__, template_folder=str(Path(__file__).parent / "templates"))

def load_cert(cert_id):
    p = CERTS_DIR / f"{cert_id}.json"
    if not p.exists():
        return None
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)

@app.route("/")
def index():
    return render_template("index.html", found=None, cert=None)

@app.route("/cert/<cert_id>")
def cert_view(cert_id):
    cert = load_cert(cert_id)
    if cert is None:
        return render_template("index.html", found=False, cert_id=cert_id), 404
    return render_template("index.html", found=True, cert=cert, cert_id=cert_id)

@app.route("/api/verify", methods=["POST"])
def api_verify():
    data = request.json or {}
    cid = data.get("certificate_id")
    if not cid:
        return jsonify({"ok": False, "error": "missing certificate_id"}), 400
    cert = load_cert(cid)
    if cert is None:
        return jsonify({"ok": False, "error": "not found"}), 404
    return jsonify({"ok": True, "certificate": cert})

if __name__ == "__main__":
    app.run(debug=True)