import sqlite3 
import re
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)
DB_NAME = "database.db"

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db_connection() as conn:
        conn.execute("""
                     CREATE TABLE IF NOT EXISTS subscribers (
                     id INTEGER PRIMARY KEY AUTOINCREMENT,
                     email TEXT UNIQUE NOT NULL,
                     created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                     )
                     """)
        conn.commit()

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/subscribe", methods=["POST"])
def subscribe():
    # Receive the email address from the request
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()

    # Validate email format
    email_regex = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
    if not email or not re.match(email_regex, email):
        return jsonify({
            "ok": False,
            "message": "Por favor, ingresá un correo electrónico válido."
        }), 400

    try:
        with get_db_connection() as conn:
            conn.execute(
                "INSERT INTO subscribers (email) VALUES (?)",
                (email,)
            )
            conn.commit()
    except sqlite3.IntegrityError:
        return jsonify({
            "ok": False,
            "message": "Este correo electrónico ya está suscrito."
        }), 409
    
    return jsonify({
        "ok": True,
        "message": "¡Listo! Te anotamos para avisarte cuando haya nuevas promos."
    }), 201

if __name__=="__main__":
    init_db()
    app.run(debug=True)
    


    
