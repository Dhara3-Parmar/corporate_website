"""Run with: python -m unittest"""
import os
import re
import sqlite3
import tempfile
import unittest
from contextlib import closing

from app import app, init_db

GOOD = {"name": "Asha", "email": "asha@example.com", "subject": "Hello", "message": "I would like a quote."}


class SiteTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.original = app.config["DATABASE"]
        app.config.update(TESTING=True, DATABASE=os.path.join(self.folder.name, "test.db"))
        init_db()
        self.client = app.test_client()

    def tearDown(self):
        app.config["DATABASE"] = self.original
        self.folder.cleanup()

    def token(self):
        html = self.client.get("/contact").get_data(as_text=True)
        return re.search(r'name="csrf_token" value="(\w+)"', html).group(1)

    def count(self):
        with closing(sqlite3.connect(app.config["DATABASE"])) as db:
            return db.execute("SELECT COUNT(*) FROM messages").fetchone()[0]

    def test_pages_load(self):
        for url in ("/", "/about", "/services", "/contact", "/static/css/style.css", "/static/js/main.js"):
            with self.client.get(url) as response:
                self.assertEqual(response.status_code, 200, url)

    def test_missing_page(self):
        self.assertEqual(self.client.get("/nothing").status_code, 404)

    def test_message_saved(self):
        response = self.client.post("/contact", data={**GOOD, "csrf_token": self.token()}, follow_redirects=True)
        self.assertIn("Your message has been received", response.get_data(as_text=True))
        self.assertEqual(self.count(), 1)

    def test_invalid_input_rejected(self):
        response = self.client.post("/contact", data={**GOOD, "email": "bad", "csrf_token": self.token()})
        self.assertIn("Enter a valid email address.", response.get_data(as_text=True))
        self.assertEqual(self.count(), 0)

    def test_missing_token_rejected(self):
        self.assertEqual(self.client.post("/contact", data=GOOD).status_code, 400)
        self.assertEqual(self.count(), 0)


if __name__ == "__main__":
    unittest.main()
