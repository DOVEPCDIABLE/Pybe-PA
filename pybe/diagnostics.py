"""Offline packaged-app smoke check, also used by desktop build CI."""
import tempfile
import threading
import urllib.request
from .server import Server


def self_check():
    import webview
    from .desktop import run_desktop
    assert callable(webview.create_window) and callable(run_desktop)
    with tempfile.TemporaryDirectory() as home:
        server = Server(0, home)
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            base = 'http://127.0.0.1:' + str(server.server_port)
            for resource in ('/', '/app.js', '/style.css'):
                with urllib.request.urlopen(base + resource, timeout=5) as response:
                    assert response.status == 200 and response.read()
            server.assistant.remember('Packaged app smoke check')
            assert server.assistant.state()['memories']
        finally:
            server.shutdown()
            server.server_close()
            worker.join()
