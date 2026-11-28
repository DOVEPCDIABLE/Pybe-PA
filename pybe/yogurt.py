"""Read-only Yogurt MCP over the user's local socket or Windows named pipe."""
import json
import os
import socket
import sys
from pathlib import Path


def profile_dir():
    if sys.platform == 'darwin':
        return Path.home() / 'Library/Application Support/Yogurt'
    if sys.platform == 'win32':
        return Path(os.environ.get('APPDATA', Path.home() / 'AppData/Roaming')) / 'Yogurt'
    return Path(os.environ.get('XDG_CONFIG_HOME', Path.home() / '.config')) / 'Yogurt'


class Yogurt:
    def __init__(self, profile=None):
        self.profile = Path(profile) if profile else profile_dir()
        self.handle = None
        self.stream = None
        self.sock = None
        self.counter = 0

    def __enter__(self):
        try:
            if sys.platform == 'win32':
                import win32file
                import win32con
                address = (self.profile / 'mcp.pipe').read_text().strip()
                if not address.startswith('\\\\.\\pipe\\yogurt-mcp-') or len(address) > 200:
                    raise ValueError('Invalid Yogurt pipe address.')
                self.handle = win32file.CreateFile(address, win32con.GENERIC_READ | win32con.GENERIC_WRITE,
                    0, None, win32con.OPEN_EXISTING, win32con.FILE_FLAG_OVERLAPPED, None)
            else:
                self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
                self.sock.settimeout(10)
                self.sock.connect(str(self.profile / 'mcp.sock'))
                self.stream = self.sock.makefile('rwb', buffering=0)
            self.rpc('initialize', {'protocolVersion': '2024-11-05', 'capabilities': {},
                                  'clientInfo': {'name': 'Pybe PA', 'version': '0.2.0'}})
            self.write({'jsonrpc': '2.0', 'method': 'notifications/initialized'})
            return self
        except Exception:
            self.__exit__(None, None, None)
            raise

    def __exit__(self, *_):
        if self.stream:
            self.stream.close()
        if self.sock:
            self.sock.close()
        if self.handle:
            self.handle.Close()

    def pipe_io(self, data=None):
        import win32file
        import win32event
        import pywintypes
        op = pywintypes.OVERLAPPED()
        op.hEvent = win32event.CreateEvent(None, True, False, None)
        try:
            if data is None:
                _, buffer = win32file.ReadFile(self.handle, 65536, op)
            else:
                _, buffer = win32file.WriteFile(self.handle, data, op)
            if win32event.WaitForSingleObject(op.hEvent, 10000) != win32event.WAIT_OBJECT_0:
                win32file.CancelIoEx(self.handle, op)
                raise TimeoutError('Yogurt did not respond within 10 seconds.')
            length = win32file.GetOverlappedResult(self.handle, op, False)
            return bytes(buffer[:length]) if data is None else b''
        finally:
            op.hEvent.Close()

    def write(self, message):
        data = (json.dumps(message) + '\n').encode()
        if self.handle:
            self.pipe_io(data)
        else:
            self.sock.sendall(data)

    def rpc(self, method, params=None):
        self.counter += 1
        self.write({'jsonrpc': '2.0', 'id': self.counter, 'method': method, 'params': params or {}})
        buffer = b''
        while len(buffer) <= 2000000:
            if self.handle:
                chunk = self.pipe_io()
            else:
                chunk = self.stream.readline(2000001 - len(buffer))
            if not chunk:
                raise ValueError('Yogurt closed the connection.')
            buffer += chunk
            if not buffer:
                raise ValueError('Yogurt closed the connection.')
            while b'\n' in buffer:
                line, buffer = buffer.split(b'\n', 1)
                result = json.loads(line)
                if result.get('id') == self.counter:
                    if result.get('error'):
                        raise ValueError('Yogurt could not complete the request.')
                    return result['result']
        raise ValueError('Yogurt response exceeds the 2 MB limit.')

    def call(self, name, arguments):
        if name not in {'list_meetings', 'get_meeting', 'get_transcript'}:
            raise ValueError('Only read-only meeting tools are available.')
        result = self.rpc('tools/call', {'name': name, 'arguments': arguments})
        text = '\n'.join(c.get('text', '') for c in result.get('content', []) if c.get('type') == 'text')
        if result.get('isError'):
            raise ValueError(text[:300])
        return text

    def meetings(self):
        return json.loads(self.call('list_meetings', {'limit': 20}))

    def import_meeting(self, assistant, meeting_id):
        if not isinstance(meeting_id, str) or not 0 < len(meeting_id) < 200:
            raise ValueError('Select a meeting first.')
        details = json.loads(self.call('get_meeting', {'id': meeting_id}))
        transcript = self.call('get_transcript', {'id': meeting_id, 'format': 'text'})
        body = json.dumps(details, ensure_ascii=False, indent=2) + '\n\nTranscript:\n' + transcript
        if len(body) > 200000:
            raise ValueError('This meeting exceeds the 200,000-character import limit. Export a shorter section from Yogurt.')
        assistant.import_text('Yogurt: ' + (details.get('title') or 'Untitled meeting'), body, 'yogurt:' + meeting_id)
        return {'title': details.get('title'), 'imported': True}
