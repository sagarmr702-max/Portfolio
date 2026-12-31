import os
from urllib.parse import urlparse, unquote

import pg8000
from flask import (
    Flask, render_template, request,
    redirect, url_for, flash, session
)


app = Flask(__name__)

app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-key")

DATABASE_URL = os.environ.get("DATABASE_URL")
print("DATABASE URL CONFIGURED:",bool(DATABASE_URL))
print("DATABASE RELATED KEYS:",[k for k in os.environ if "DATABASE" in k.upper()])
ADMIN_USERNAME = (os.environ.get("ADMIN_USERNAME") or "").strip()
ADMIN_PASSWORD = (os.environ.get("ADMIN_PASSWORD")or "").strip()

def get_db_connection():
    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL is not configured")

    db = urlparse(DATABASE_URL)

    return pg8000.connect(
        host=db.hostname,
        port=db.port or 5432,
        database=db.path.lstrip("/"),
        user=unquote(db.username or ""),
        password=unquote(db.password or "")
    )


def create_table():
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS contacts (
                id BIGSERIAL PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                subject TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
        cursor.close()
    finally:
        conn.close()


@app.route("/")
def home():
    return render_template("index.html")


# CONTACT FORM
@app.route("/contact", methods=["POST"])
def contact():
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    subject = request.form.get("subject", "").strip()
    message = request.form.get("message", "").strip()

    if not all([name, email, subject, message]):
        flash("Please fill all fields.")
        return redirect(url_for("home") + "#contact")

    conn = get_db_connection()

    try:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO contacts (name, email, subject, message)
            VALUES (%s, %s, %s, %s)
        """, (name, email, subject, message))

        conn.commit()
        cursor.close()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()

    flash("Your message has been submitted successfully!")
    return redirect(url_for("home") + "#contact")


# ADMIN LOGIN
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():

    if request.method == "POST":
        username = request.form.get("username","").strip()
        password = request.form.get("password", "")
        print("ADMIN USER CONFIGURED:",bool(ADMIN_USERNAME))
        print("ADMIN PASSWORD CONFIGURED:",bool(ADMIN_PASSWORD))
        print("ADMIN ENV KEYS:",[k for k in os.environ if "ADMIN" in k])
        
        if (
            ADMIN_USERNAME and ADMIN_PASSWORD
            and username == ADMIN_USERNAME
            and password == ADMIN_PASSWORD
        ):
            session.clear()
            session["admin_logged_in"] = True
            return redirect(url_for("admin_dashboard"))

        flash("Invalid username or password.")

    return render_template("admin_login.html")


# ADMIN DASHBOARD
@app.route("/admin")
def admin_dashboard():

    if not session.get("admin_logged_in"):
        return redirect(url_for("admin_login"))

    create_table()

    conn = get_db_connection()

    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, name, email, subject, message, created_at
            FROM contacts
            ORDER BY created_at DESC
        """)

        rows = cursor.fetchall()
        columns = [col[0] for col in cursor.description]

        messages = [
            dict(zip(columns, row)) for row in rows
        ]

        cursor.close()

    finally:
        conn.close()

    return render_template(
        "admin.html",
        messages=messages,
        total=len(messages)
    )


# DELETE MESSAGE
@app.route("/admin/delete/<int:message_id>", methods=["POST"])
def delete_message(message_id):

    if not session.get("admin_logged_in"):
        return redirect(url_for("admin_login"))

    conn = get_db_connection()

    try:
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM contacts WHERE id = %s",
            (message_id,)
        )
        conn.commit()
        cursor.close()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()

    flash("Message deleted successfully.")
    return redirect(url_for("admin_dashboard"))


# ADMIN LOGOUT
@app.route("/admin/logout")
def admin_logout():
    session.clear()
    return redirect(url_for("admin_login"))


if __name__ == "__main__":
    app.run(debug=True)