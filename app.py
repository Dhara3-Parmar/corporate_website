"""Corporate website: Flask backend with a contact form saved to SQLite."""
import os
import re
import secrets
import sqlite3
from contextlib import closing
from datetime import datetime

from flask import Flask, abort, flash, redirect, render_template, request, session, url_for

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

# Change your company details here. Every page updates automatically.
COMPANY = {
    "name": "Northbridge Solutions",
    "tagline": "Technology services for growing businesses",
    "email": "info@example.com",
    "phone": "+91 00000 00000",
    "address": "Your office address, City, India",
}

SERVICES = [
    {"title": "Web Development", "text": "Fast, responsive websites and web applications that work on every screen."},
    {"title": "Software Solutions", "text": "Custom tools that replace manual work and fit the way your team operates."},
    {"title": "Cloud Services", "text": "Hosting, migration and backup planned around reliability and cost."},
    {"title": "Data and Reporting", "text": "Clear dashboards and reports that help you make decisions."},
    {"title": "IT Consulting", "text": "Practical advice on choosing and using the right technology."},
    {"title": "Support and Maintenance", "text": "Updates, fixes and monitoring to keep your systems healthy."},
]

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
app.config["DATABASE"] = os.path.join(BASE_DIR, "messages.db")
app.config["MAX_CONTENT_LENGTH"] = 64 * 1024


def init_db():
    with closing(sqlite3.connect(app.config["DATABASE"])) as db, db:
        db.execute(
            """CREATE TABLE IF NOT EXISTS messages (
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   name TEXT NOT NULL,
                   email TEXT NOT NULL,
                   subject TEXT NOT NULL,
                   message TEXT NOT NULL,
                   created_at TEXT NOT NULL)"""
        )


def csrf_token():
    """Return a per-visitor token that protects the form from forged requests."""
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(16)
    return session["csrf_token"]


@app.context_processor
def inject_globals():
    return {"company": COMPANY, "year": datetime.now().year, "csrf_token": csrf_token}


def validate(form):
    errors = {}
    if not 2 <= len(form["name"]) <= 80:
        errors["name"] = "Enter your name (2 to 80 characters)."
    if len(form["email"]) > 120 or not EMAIL_RE.match(form["email"]):
        errors["email"] = "Enter a valid email address."
    if not 3 <= len(form["subject"]) <= 120:
        errors["subject"] = "Enter a subject (3 to 120 characters)."
    if not 10 <= len(form["message"]) <= 2000:
        errors["message"] = "Enter a message (10 to 2000 characters)."
    return errors


@app.route("/")
def home():
    return render_template("index.html", services=SERVICES[:3])


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/services")
def services():
    return render_template("services.html", services=SERVICES)


@app.route("/contact", methods=["GET", "POST"])
def contact():
    form = {"name": "", "email": "", "subject": "", "message": ""}
    errors = {}
    if request.method == "POST":
        sent = request.form.get("csrf_token", "")
        if not secrets.compare_digest(sent.encode(), csrf_token().encode()):
            abort(400)
        form = {key: request.form.get(key, "").replace("\r\n", "\n").strip() for key in form}
        # Hidden "website" field: people leave it empty, spam bots fill it in.
        if request.form.get("website"):
            return redirect(url_for("contact"))
        errors = validate(form)
        if not errors:
            with closing(sqlite3.connect(app.config["DATABASE"])) as db, db:
                db.execute(
                    "INSERT INTO messages (name, email, subject, message, created_at) VALUES (?, ?, ?, ?, ?)",
                    (*form.values(), datetime.now().isoformat(timespec="seconds")),
                )
            flash("Thank you. Your message has been received.")
            return redirect(url_for("contact"))
    return render_template("contact.html", form=form, errors=errors)


@app.errorhandler(400)
def bad_request(_error):
    return render_template("error.html", code=400, text="Your session expired. Reload the form and try again."), 400


@app.errorhandler(404)
def not_found(_error):
    return render_template("error.html", code=404, text="The page you are looking for does not exist."), 404


init_db()

if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
