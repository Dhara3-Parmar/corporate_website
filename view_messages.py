"""Print the messages sent through the contact form."""
import sqlite3
from contextlib import closing

from app import app

with closing(sqlite3.connect(app.config["DATABASE"])) as db:
    rows = db.execute("SELECT * FROM messages ORDER BY id DESC").fetchall()

if not rows:
    print("No messages yet.")
for number, name, email, subject, message, created in rows:
    print(f"#{number}  {created}\nFrom: {name} <{email}>\nSubject: {subject}\n{message}\n{'-' * 40}")
