# Corporate website (HTML, CSS, JavaScript, Bootstrap, Python Flask)

## Run it (Python 3.9 or newer)
Open a terminal inside this folder.

Windows:

    py -m venv venv
    venv\Scripts\python -m pip install -r requirements.txt
    venv\Scripts\python app.py

macOS / Linux:

    python3 -m venv venv
    venv/bin/python -m pip install -r requirements.txt
    venv/bin/python app.py

Then open http://127.0.0.1:5000

Bootstrap loads from the internet (CDN), so stay online.

## Common tasks (use the same venv python as above)
- Read contact messages: `python view_messages.py`
- Run tests: `python -m unittest`
- Change company name, email, phone, services: top of `app.py`
- Change other text: `templates/`
- Change colours: top of `static/css/style.css`

## Before going live
- Replace all placeholder details.
- Set a fixed, long, random `SECRET_KEY` environment variable.
- Use a production server (e.g. Waitress or Gunicorn), not `python app.py`.
- Use a host with persistent storage, or `messages.db` can be lost.
- The form saves messages only. It does not send email.
