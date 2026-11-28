"""Loopback-only browser interface with per-launch capability authentication."""
import hmac
import json
import secrets
import threading
import urllib.error
from urllib.parse import urlsplit
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from .core import Assistant, request_json
from .outlook import Outlook
from .dependencies import Dependencies
from .yogurt import Yogurt


class Server(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, port=8765, home=None):
        self.assistant = Assistant(home)
        self.outlook = Outlook()
        self.dependencies = Dependencies(self.assistant)
        self.desktop_action = None
        self.token = secrets.token_urlsafe(32)
        self.mutation_lock = threading.Lock()
        super().__init__(("127.0.0.1", port), Handler)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass  # Requests may contain personal data. No request logs.

    def send(self, code, data, content_type="application/json"):
        body = json.dumps(data).encode() if content_type == "application/json" else data
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
        self.end_headers()
        self.wfile.write(body)

    def authorized(self):
        expected_host = "127.0.0.1:" + str(self.server.server_port)
        if self.headers.get("Host") != expected_host:
            self.send(403, {"error": "Use the launch URL on 127.0.0.1."})
            return False
        origin = self.headers.get("Origin")
        if origin and origin != "http://" + expected_host:
            self.send(403, {"error": "Untrusted origin"})
            return False
        if self.path.startswith("/api/") and not hmac.compare_digest(self.headers.get("X-Pybe-Token", ""), self.server.token):
            self.send(401, {"error": "Open the full launch URL printed in your terminal."})
            return False
        return True

    def do_GET(self):
        if not self.authorized():
            return
        if self.path == "/api/state":
            data = self.server.assistant.state()
            data["outlook_connected"] = bool(self.server.outlook.token)
            data["desktop"] = self.server.desktop_action is not None
            self.send(200, data)
        elif self.path == "/api/health":
            self.send(200, self.server.dependencies.status())
        elif urlsplit(self.path).path in {"/", "/app.js", "/style.css"}:
            name = {"/": "index.html", "/app.js": "app.js", "/style.css": "style.css"}[urlsplit(self.path).path]
            mime = {"index.html": "text/html; charset=utf-8", "app.js": "text/javascript; charset=utf-8", "style.css": "text/css; charset=utf-8"}[name]
            self.send(200, (Path(__file__).parent / "web" / name).read_bytes(), mime)
        else:
            self.send(404, {"error": "Not found"})

    def do_POST(self):
        if not self.authorized():
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 300000:
                raise ValueError("Request must contain JSON, up to 300 KB.")
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict):
                raise ValueError("Expected a JSON object")
            if not self.server.mutation_lock.acquire(blocking=False):
                self.send(409, {"error": "Another task is running. Try again when it finishes."})
                return
            try:
                result = self.dispatch(data)
            finally:
                self.server.mutation_lock.release()
            self.send(200, result or {"ok": True})
        except (ValueError, TypeError, KeyError) as error:
            self.send(400, {"error": str(error)[:300]})
        except urllib.error.HTTPError as error:
            self.send(502, {"error": "Integration returned HTTP " + str(error.code) + ". Check sign-in, permissions, and model availability."})
        except OSError:
            self.send(502, {"error": "Connection or file access failed. For AI tasks, start Ollama and download the selected model."})
        except Exception:
            self.send(500, {"error": "Task failed. Your saved data is preserved."})

    def dispatch(self, data):
        app = self.server.assistant
        if self.path == "/api/dependencies/download":
            return self.server.dependencies.open_download(data['name'])
        if self.path == "/api/dependencies/start":
            return self.server.dependencies.start(data['name'])
        if self.path == "/api/dependencies/model":
            return self.server.dependencies.pull_model()
        if self.path == "/api/desktop/floating":
            if not self.server.desktop_action:
                raise ValueError('Launch Pybe in desktop mode to use floating windows.')
            return self.server.desktop_action()
        if self.path == "/api/yogurt/list":
            try:
                with Yogurt() as client:
                    return {'meetings': client.meetings()}
            except (OSError, ImportError):
                raise ValueError('Open Yogurt and enable Settings → AI apps. Windows source installs also need the desktop dependencies.') from None
        if self.path == "/api/yogurt/import":
            try:
                with Yogurt() as client:
                    return client.import_meeting(app, data['id'])
            except (OSError, ImportError):
                raise ValueError('Yogurt is unavailable. Open it, enable Settings → AI apps and try again.') from None
        if self.path == "/api/run":
            return app.run(data["agent"], data["prompt"], data.get("text", ""))
        if self.path == "/api/workflow":
            return app.workflow(data["name"], data["prompt"], data.get("text", ""))
        if self.path == "/api/settings":
            app.settings(data["model"], data["folders"])
        elif self.path == "/api/import":
            app.import_text(data["title"], data["body"])
        elif self.path == "/api/index":
            return app.index()
        elif self.path == "/api/memory":
            app.remember(data["body"])
        elif self.path == "/api/delete":
            app.delete(data["collection"], data["id"])
        elif self.path == "/api/outlook/begin":
            return self.server.outlook.begin(data["client_id"])
        elif self.path == "/api/outlook/poll":
            return self.server.outlook.poll()
        elif self.path == "/api/outlook/sync":
            return self.server.outlook.sync(app)
        elif self.path == "/api/outlook/disconnect":
            self.server.outlook = Outlook()
        else:
            raise ValueError("Unknown action")
