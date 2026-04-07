"""
Vulnerable Web Application for CyberShishya Cyber Range
WARNING: This application is INTENTIONALLY VULNERABLE for educational purposes.
DO NOT deploy this in production or on any public-facing server.
"""

import os
import sqlite3
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    send_from_directory,
    flash,
)

app = Flask(__name__)
app.secret_key = "super-insecure-key-for-ctf-lab"

DB_PATH = "vuln_lab.db"
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def init_db():
    """Initialize the SQLite database with pre-seeded users."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            role TEXT DEFAULT 'user',
            secret TEXT DEFAULT ''
        )
    """
    )
    # Pre-seed users
    try:
        cursor.execute(
            "INSERT INTO users (username, password, role, secret) VALUES (?, ?, ?, ?)",
            ("admin", "admin123", "admin", "FLAG{sql_master_2024}"),
        )
    except sqlite3.IntegrityError:
        pass
    try:
        cursor.execute(
            "INSERT INTO users (username, password, role, secret) VALUES (?, ?, ?, ?)",
            ("user1", "password1", "user", "No flag for regular users"),
        )
    except sqlite3.IntegrityError:
        pass
    conn.commit()
    conn.close()


@app.route("/")
def index():
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    rows = None

    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        # VULNERABLE: SQL Injection via string formatting
        query = f"SELECT * FROM users WHERE username='{username}' AND password='{password}'"

        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        try:
            cursor.execute(query)
            rows = cursor.fetchall()

            if rows:
                session["logged_in"] = True
                session["username"] = rows[0]["username"]
                session["role"] = rows[0]["role"]

                # If the SQL injection returned the secret column, pass it along
                result_data = []
                for row in rows:
                    result_data.append(
                        {
                            "id": row["id"],
                            "username": row["username"],
                            "role": row["role"],
                            "secret": row["secret"],
                        }
                    )
                session["query_results"] = result_data

                conn.close()
                return redirect(url_for("dashboard"))
            else:
                error = "Invalid credentials. Try again."
        except Exception as e:
            error = f"Database error: {str(e)}"

        conn.close()

    return render_template("login.html", error=error)


@app.route("/dashboard")
def dashboard():
    if not session.get("logged_in"):
        return redirect(url_for("login"))

    username = session.get("username", "unknown")
    role = session.get("role", "user")
    query_results = session.get("query_results", [])

    return render_template(
        "dashboard.html",
        username=username,
        role=role,
        query_results=query_results,
    )


@app.route("/upload", methods=["GET", "POST"])
def upload():
    if not session.get("logged_in"):
        return redirect(url_for("login"))

    message = None
    flag = None

    if request.method == "POST":
        if "file" not in request.files:
            message = "No file selected."
        else:
            f = request.files["file"]
            if f.filename == "":
                message = "No file selected."
            else:
                # VULNERABLE: No file validation at all - accepts anything
                # No filename sanitization - stores as-is
                filepath = os.path.join(UPLOAD_FOLDER, f.filename)
                f.save(filepath)
                message = f"File '{f.filename}' uploaded successfully!"

                # Check if the uploaded file is a dangerous type
                if f.filename.endswith((".php", ".py", ".sh", ".jsp", ".asp", ".aspx")):
                    flag = "FLAG{upload_ninja_2024}"

    # List all uploaded files
    uploaded_files = os.listdir(UPLOAD_FOLDER)

    return render_template(
        "upload.html",
        message=message,
        flag=flag,
        uploaded_files=uploaded_files,
    )


@app.route("/uploads/<filename>")
def uploaded_file(filename):
    # VULNERABLE: Serves any file without restriction
    return send_from_directory(UPLOAD_FOLDER, filename)


@app.route("/secret-admin-panel")
def secret_admin_panel():
    return render_template_string(
        """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Secret Admin Panel</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            background: #0a0a0a;
            color: #e0e0e0;
            font-family: 'Courier New', monospace;
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
        }
        .container {
            background: #1a1a2e;
            border: 2px solid #e94560;
            border-radius: 12px;
            padding: 40px;
            max-width: 600px;
            text-align: center;
            box-shadow: 0 0 40px rgba(233, 69, 96, 0.3);
        }
        h1 { color: #e94560; margin-bottom: 20px; font-size: 28px; }
        .flag-box {
            background: #0f3460;
            border: 2px dashed #16c79a;
            border-radius: 8px;
            padding: 20px;
            margin: 20px 0;
            font-size: 22px;
            color: #16c79a;
            font-weight: bold;
            letter-spacing: 1px;
        }
        p { line-height: 1.6; margin-bottom: 10px; color: #a0a0a0; }
        .congrats { color: #16c79a; font-size: 18px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>Secret Admin Panel</h1>
        <p class="congrats">Congratulations! You found the hidden panel!</p>
        <div class="flag-box">FLAG{secret_panel_found}</div>
        <p>You discovered this page through directory enumeration or source code analysis.</p>
        <p>In real-world scenarios, hidden admin panels are a common vulnerability.</p>
        <a href="/dashboard" style="color: #e94560; text-decoration: none;">Back to Dashboard</a>
    </div>
</body>
</html>
"""
    )


# Need render_template_string for the secret panel
from flask import render_template_string


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=True)
