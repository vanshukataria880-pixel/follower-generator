from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "change_this_secret_key_123"   # session ke liye zaroori hai

DB_FILE = "database.db"

# ---------- ADMIN CREDENTIALS (yahan apna username/password daal sakte ho) ----------
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"


# ---------- DATABASE SETUP ----------
def init_db():
    """Agar database.db file nahi hai to naya bana dega aur users table create karega"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            nickname TEXT NOT NULL,
            quantity INTEGER NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def get_db_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row   # isse hum column name se data nikal sakte hain
    return conn


# ---------- ROUTE 1: Normal user form (username + nickname + quantity fill karega) ----------
@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        nickname = request.form.get("nickname", "").strip()
        quantity = request.form.get("quantity", "").strip()

        if username and nickname and quantity:
            conn = get_db_connection()
            conn.execute(
                "INSERT INTO users (username, nickname, quantity) VALUES (?, ?, ?)",
                (username, nickname, quantity)
            )
            conn.commit()
            conn.close()
            return render_template("confirmation.html", username=username, nickname=nickname, quantity=quantity)
        else:
            flash("Sabhi fields fill karo!", "error")

    return render_template("index.html")


# ---------- ROUTE 2: Admin login page ----------
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session["is_admin"] = True   # session me mark kar do ki admin login hai
            return redirect(url_for("admin_dashboard"))
        else:
            flash("Galat username ya password!", "error")

    return render_template("admin_login.html")


# ---------- ROUTE 3: Admin dashboard (sirf login ke baad dikhega) ----------
@app.route("/admin/dashboard")
def admin_dashboard():
    if not session.get("is_admin"):
        flash("Pehle login karo!", "error")
        return redirect(url_for("admin_login"))

    conn = get_db_connection()
    users = conn.execute("SELECT * FROM users ORDER BY id DESC").fetchall()
    conn.close()

    return render_template("dashboard.html", users=users)

# ---------- ROUTE: Delete entry (sirf admin ke liye) ----------
@app.route("/admin/delete/<int:user_id>")
def delete_user(user_id):
    if not session.get("is_admin"):
        flash("Pehle login karo!", "error")
        return redirect(url_for("admin_login"))

    conn = get_db_connection()
    conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
    conn.commit()
    conn.close()
    flash("Entry delete ho gayi!", "success")
    return redirect(url_for("admin_dashboard"))


# ---------- ROUTE 4: Logout ----------
# ---------- ROUTE 4: Logout ----------
@app.route("/admin/logout")
def admin_logout():
    session.pop("is_admin", None)
    flash("Logout ho gaya!", "success")
    return redirect(url_for("admin_login"))


if __name__ == "__main__":
    init_db()               # server start hote hi database check/create ho jayega
    app.run(debug=True, host="0.0.0.0")