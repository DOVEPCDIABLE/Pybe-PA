"""Dependency diagnostics and fixed, user-triggered installation/start actions."""
import importlib.util
import os
import shutil
import subprocess
import sys
import threading
import webbrowser
from pathlib import Path
from .core import request_json
from .yogurt import Yogurt, profile_dir

DOWNLOADS = {
    'ollama': 'https://ollama.com/download/windows' if sys.platform == 'win32' else 'https://ollama.com/download/mac',
    'yogurt': 'https://github.com/FrigadeHQ/yogurt/releases/latest',
    'webview2': 'https://developer.microsoft.com/en-us/microsoft-edge/webview2/#download-section',
}


def app_path(name):
    if name not in {'ollama', 'yogurt'}:
        raise ValueError('Unknown application')
    if sys.platform == 'darwin':
        for base in (Path('/Applications'), Path.home() / 'Applications'):
            path = base / (name.capitalize() + '.app')
            if path.is_dir():
                return str(path)
    if sys.platform == 'win32':
        local = Path(os.environ.get('LOCALAPPDATA', Path.home() / 'AppData/Local'))
        for path in (local / 'Programs' / name.capitalize() / (name.capitalize() + '.exe'),
                     local / name.capitalize() / (name.capitalize() + '.exe'),
                     Path(os.environ.get('PROGRAMFILES', 'C:/Program Files')) / name.capitalize() / (name.capitalize() + '.exe')):
            if path.is_file():
                return str(path)
    return shutil.which(name)


def webview2_available():
    if sys.platform != 'win32':
        return True
    import winreg
    for hive in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
        for prefix in ('SOFTWARE\\Microsoft\\EdgeUpdate\\Clients', 'SOFTWARE\\WOW6432Node\\Microsoft\\EdgeUpdate\\Clients'):
            try:
                with winreg.OpenKey(hive, prefix) as root:
                    for index in range(winreg.QueryInfoKey(root)[0]):
                        with winreg.OpenKey(root, winreg.EnumKey(root, index)) as child:
                            try:
                                name = winreg.QueryValueEx(child, 'name')[0]
                                version = winreg.QueryValueEx(child, 'pv')[0]
                                if 'webview2' in name.lower() and version != '0.0.0.0':
                                    return True
                            except OSError:
                                pass
            except OSError:
                pass
    return False


class Dependencies:
    def __init__(self, assistant):
        self.assistant = assistant
        self.download = {'status': 'idle'}
        self.lock = threading.Lock()

    def status(self):
        models = []
        running = False
        try:
            models = [m['name'] for m in request_json('http://127.0.0.1:11434/api/tags', timeout=3).get('models', [])]
            running = True
        except (OSError, ValueError, KeyError):
            pass
        endpoint = profile_dir() / ('mcp.pipe' if sys.platform == 'win32' else 'mcp.sock')
        yogurt_running = False
        if endpoint.exists():
            try:
                with Yogurt() as client:
                    client.rpc('ping')
                yogurt_running = True
            except Exception:
                pass
        model = self.assistant.config['model']
        ready = model in models or (':' not in model and model + ':latest' in models)
        return {'ollama': running, 'models': models, 'ready': ready,
                'apps': {'ollama': {'installed': bool(app_path('ollama')) or running, 'running': running, 'url': DOWNLOADS['ollama']},
                         'yogurt': {'installed': bool(app_path('yogurt')) or yogurt_running, 'connected': yogurt_running,
                                    'url': DOWNLOADS['yogurt'], 'note': 'Enable Settings → AI apps in Yogurt, then list meetings to confirm read access.'},
                         'desktop': {'available': importlib.util.find_spec('webview') is not None},
                         'webview2': {'available': webview2_available(), 'required': sys.platform == 'win32', 'url': DOWNLOADS['webview2']}},
                'model_download': dict(self.download)}

    def open_download(self, name):
        if name not in DOWNLOADS:
            raise ValueError('Unknown download')
        webbrowser.open(DOWNLOADS[name])
        return {'opened': name}

    def start(self, name):
        path = app_path(name)
        if not path:
            raise ValueError('Application not found. Download and install it first, then recheck.')
        if sys.platform == 'darwin' and path.endswith('.app'):
            command = ['open', path]
        else:
            command = [path] + (['serve'] if name == 'ollama' else [])
        subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0)
        return {'started': name, 'note': 'Starting. Recheck readiness in a few seconds.'}

    def pull_model(self):
        with self.lock:
            if self.download['status'] == 'downloading':
                return dict(self.download)
            model = self.assistant.config['model']
            self.download = {'status': 'downloading', 'model': model}
        def pull():
            try:
                request_json('http://127.0.0.1:11434/api/pull', {'name': model, 'stream': False}, timeout=1800)
                self.download = {'status': 'complete', 'model': model}
            except Exception:
                self.download = {'status': 'failed', 'model': model, 'error': 'Download failed. Check Ollama, internet access and disk space, then retry.'}
        threading.Thread(target=pull, daemon=True).start()
        return dict(self.download)
