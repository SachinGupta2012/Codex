from __future__ import annotations

import html
import sqlite3
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "site.db"


def init_db() -> None:
    with sqlite3.connect(DATABASE) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def add_message(name: str, message: str) -> None:
    with sqlite3.connect(DATABASE) as conn:
        conn.execute(
            "INSERT INTO messages (name, message) VALUES (?, ?)",
            (name.strip(), message.strip()),
        )


def get_messages() -> list[tuple[str, str, str]]:
    with sqlite3.connect(DATABASE) as conn:
        rows = conn.execute(
            "SELECT name, message, created_at FROM messages ORDER BY id DESC"
        ).fetchall()
    return rows


def render_index() -> str:
    items = []
    for name, message, created_at in get_messages():
        items.append(
            f"""
            <li>
              <strong>{html.escape(name)}</strong>
              <span class=\"time\">{html.escape(created_at)}</span>
              <p>{html.escape(message)}</p>
            </li>
            """
        )
    messages_html = "\n".join(items) or "<p>No messages yet. Be the first one to post!</p>"

    return f"""<!doctype html>
<html lang=\"en\">
  <head>
    <meta charset=\"utf-8\">
    <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">
    <title>Simple Message Board</title>
    <style>
      body {{ margin: 0; padding: 2rem; background: #f4f6f8; color: #1f2937; font-family: system-ui, sans-serif; }}
      main {{ max-width: 700px; margin: 0 auto; background: #fff; padding: 1.5rem; border-radius: 12px; box-shadow: 0 8px 24px rgba(0, 0, 0, 0.08); }}
      form {{ display: grid; gap: 1rem; margin: 1rem 0 2rem; }}
      label {{ display: grid; gap: 0.4rem; font-weight: 600; }}
      input, textarea, button {{ font: inherit; padding: 0.6rem; border-radius: 8px; border: 1px solid #d1d5db; }}
      button {{ background: #2563eb; border: none; color: white; cursor: pointer; font-weight: 600; }}
      ul {{ list-style: none; padding: 0; display: grid; gap: 0.8rem; }}
      li {{ border: 1px solid #e5e7eb; border-radius: 8px; padding: 0.75rem; }}
      .time {{ margin-left: 0.5rem; color: #6b7280; font-size: 0.85rem; }}
      p {{ margin-bottom: 0; }}
    </style>
  </head>
  <body>
    <main>
      <h1>Simple Message Board</h1>
      <p>Posts are saved in a SQLite database.</p>

      <form method=\"post\" action=\"/add\">
        <label>
          Name
          <input type=\"text\" name=\"name\" placeholder=\"Your name\" required>
        </label>

        <label>
          Message
          <textarea name=\"message\" rows=\"3\" placeholder=\"Write something...\" required></textarea>
        </label>

        <button type=\"submit\">Post message</button>
      </form>

      <section>
        <h2>Recent Messages</h2>
        <ul>{messages_html}</ul>
      </section>
    </main>
  </body>
</html>"""


class MessageBoardHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:  # noqa: N802
        if self.path != "/":
            self.send_error(HTTPStatus.NOT_FOUND)
            return

        content = render_index().encode("utf-8")
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_POST(self) -> None:  # noqa: N802
        if self.path != "/add":
            self.send_error(HTTPStatus.NOT_FOUND)
            return

        length = int(self.headers.get("Content-Length", "0"))
        raw_data = self.rfile.read(length).decode("utf-8")
        form_data = parse_qs(raw_data)

        name = form_data.get("name", [""])[0].strip()
        message = form_data.get("message", [""])[0].strip()
        if name and message:
            add_message(name, message)

        self.send_response(HTTPStatus.SEE_OTHER)
        self.send_header("Location", "/")
        self.end_headers()


def run() -> None:
    init_db()
    server = HTTPServer(("0.0.0.0", 5000), MessageBoardHandler)
    print("Serving on http://localhost:5000")
    server.serve_forever()


if __name__ == "__main__":
    run()
