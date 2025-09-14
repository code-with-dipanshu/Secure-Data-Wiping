# desktop_app/certificate_maker.py
import json
from uuid import uuid4
from datetime import datetime
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
import qrcode

# Verification base (demo)
VERIFY_BASE = "http://127.0.0.1:5000/cert"

def generate_certificate_for_files(meta: dict, outdir: Path):
    outdir.mkdir(parents=True, exist_ok=True)
    cert_id = str(uuid4())
    timestamp = datetime.utcnow().isoformat() + "Z"
    cert = {
        "certificate_id": cert_id,
        "timestamp": timestamp,
        "device": meta.get("device"),
        "files": meta.get("files"),
        "risk": meta.get("risk")
    }
    json_path = outdir / f"{cert_id}.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(cert, f, indent=2)

    # create PDF
    pdf_path = outdir / f"{cert_id}.pdf"
    c = canvas.Canvas(str(pdf_path), pagesize=A4)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, 800, "SecureWipe Pro - Deletion Certificate (Demo)")
    c.setFont("Helvetica", 10)
    c.drawString(50, 780, f"Certificate ID: {cert_id}")
    c.drawString(50, 765, f"Timestamp (UTC): {timestamp}")
    c.drawString(50, 750, f"Device: {cert.get('device')}")
    c.drawString(50, 735, f"Risk Level: {cert.get('risk')}")
    c.drawString(50, 720, "Files deleted:")
    y = 705
    for fpath in cert.get("files", [])[:30]:
        c.drawString(60, y, f"- {fpath}")
        y -= 12
        if y < 60:
            c.showPage()
            y = 800
    c.showPage()
    c.save()

    # QR image linking to verify page
    qr_url = f"{VERIFY_BASE}/{cert_id}"
    img = qrcode.make(qr_url)
    qr_path = outdir / f"{cert_id}_qr.png"
    img.save(qr_path)

    # return path of json cert
    return json_path