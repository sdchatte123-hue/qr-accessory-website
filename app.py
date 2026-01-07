from flask import Flask, render_template, request
import sqlite3
import qrcode
import os
import uuid
import tempfile

app = Flask(__name__)

# ===== DATABASE PATH FIX =====
# Store database in TEMP folder (safe on OneDrive)
DB_PATH = os.path.join(tempfile.gettempdir(), "database.db")
# Base folder for QR codes
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def get_db():
    return sqlite3.connect(DB_PATH)

# ===== CREATE TABLE IF NOT EXISTS =====
with get_db() as db:
    db.execute("""
    CREATE TABLE IF NOT EXISTS items (
        id TEXT,
        name TEXT,
        item TEXT,
        phone TEXT
    )
    """)

# ===== HOME PAGE (FORM) =====
@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        owner = request.form["name"]
        item = request.form["item"]
        phone = request.form["phone"]

        unique_id = str(uuid.uuid4())

        # Save to database
        db = get_db()
        db.execute("INSERT INTO items VALUES (?,?,?,?)",
                   (unique_id, owner, item, phone))
        db.commit()

        # Generate QR code
        link = request.host_url + "view/" + unique_id
        qr = qrcode.make(link)

        # Save QR code image in project folder
        qr_folder = os.path.join(BASE_DIR, "static", "qr_codes")
        if not os.path.exists(qr_folder):
            os.makedirs(qr_folder)

        qr_path = os.path.join(qr_folder, f"{unique_id}.png")
        qr.save(qr_path)

        # Flask relative path for HTML
        qr_relative_path = f"static/qr_codes/{unique_id}.png"

        return render_template("index.html", qr=qr_relative_path)

    return render_template("index.html")

# ===== VIEW PAGE (WHEN SCANNED) =====
@app.route("/view/<id>")
def view(id):
    db = get_db()
    data = db.execute("SELECT * FROM items WHERE id=?", (id,)).fetchone()
    return render_template("view.html", data=data)

# ===== RUN SERVER =====
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)