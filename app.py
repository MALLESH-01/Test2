import errno
import os
import sqlite3
import urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "employee_db.sqlite")


class ReusableHTTPServer(HTTPServer):
    allow_reuse_address = True


def ensure_database():
    """Create the SQLite database and seed sample data if needed."""
    os.makedirs(BASE_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    with conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS employees (name TEXT NOT NULL)"
        )
        cursor = conn.execute("SELECT COUNT(*) FROM employees")
        count = cursor.fetchone()[0]
        if count == 0:
            conn.execute(
                "INSERT INTO employees (name) VALUES (?)",
                ("JOHN",),
            )
    conn.close()


class SimpleRequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urllib.parse.unquote(self.path.split("?", 1)[0])

        if path == "/":
            self.respond_text("Welcome!")
            return

        if path == "/how are you":
            self.respond_text("I am good, how about you?")
            return

        if path == "/read from database":
            names = self.read_employees()
            self.respond_text(",".join(names))
            return

        self.send_response(404)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(b"Not Found")

    def read_employees(self):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.execute("SELECT name FROM employees")
        rows = [row[0] for row in cursor.fetchall()]
        conn.close()
        return rows

    def respond_text(self, text):
        encoded = text.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def log_message(self, format, *args):
        return


def run_server(port=5000, max_attempts=10):
    ensure_database()
    for offset in range(max_attempts):
        try:
            current_port = port + offset
            server = ReusableHTTPServer(("0.0.0.0", current_port), SimpleRequestHandler)
            print(f"Serving on http://0.0.0.0:{current_port}", flush=True)
            server.serve_forever()
            return
        except OSError as exc:
            if exc.errno == errno.EADDRINUSE:
                print(f"Port {current_port} busy, trying {current_port + 1}...", flush=True)
                continue
            raise
    raise OSError(f"Unable to bind to ports {port}-{port + max_attempts - 1}")


if __name__ == "__main__":
    import sys
    default_port = int(os.environ.get("PORT", "5000"))
    if len(sys.argv) > 1:
        try:
            default_port = int(sys.argv[1])
        except ValueError:
            raise ValueError("Port must be a number")
    run_server(port=default_port)
