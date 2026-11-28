import json
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path
from unittest.mock import patch
from pybe.core import Assistant
from pybe.server import Server


class CoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.app = Assistant(self.root / 'data')

    def test_folder_retrieval_and_revocation(self):
        folder = self.root / 'notes'
        folder.mkdir()
        (folder / 'meeting.md').write_text('Launch project: Alice owns the prototype by Friday.')
        (folder / '.secret.txt').write_text('hidden')
        self.app.settings('qwen3:0.6b', [str(folder)])
        self.assertEqual(self.app.index()['indexed'], 1)
        self.assertIn('Alice', self.app.context('project prototype')[0])
        self.app.settings('qwen3:0.6b', [])
        self.assertEqual(self.app.state()['documents'], [])

    def test_deleted_file_removed_on_reindex(self):
        folder = self.root / 'notes'; folder.mkdir()
        file = folder / 'a.txt'; file.write_text('project alpha')
        self.app.settings('qwen3:0.6b', [str(folder)])
        self.app.index(); file.unlink(); self.app.index()
        self.assertEqual(self.app.state()['documents'], [])

    def test_symlink_escape(self):
        folder = self.root / 'notes'; folder.mkdir()
        secret = self.root / 'private.txt'; secret.write_text('secret')
        try:
            (folder / 'link.txt').symlink_to(secret)
        except OSError:
            self.skipTest('Symlinks unavailable for this user')
        self.app.settings('qwen3:0.6b', [str(folder)])
        self.assertEqual(self.app.index()['indexed'], 0)

    def test_workflow_and_explicit_memory(self):
        self.app.remember('Use British English.')
        self.app.import_text('Meeting', 'Alice owns prototype for Friday.')
        with patch('pybe.core.request_json', return_value={'message': {'content': 'Draft plan'}}) as call:
            result = self.app.workflow('meeting-followup', 'Summarise prototype meeting')
        self.assertEqual(len(result['steps']), 2)
        self.assertIn('British English', call.call_args_list[0].args[1]['messages'][0]['content'])
        self.assertEqual(len(self.app.state()['runs']), 2)
        self.assertEqual(Assistant(self.root / 'data').state()['memories'][0]['body'], 'Use British English.')

    def test_upsert_and_delete(self):
        self.app.import_text('Mail', 'one', 'outlook:mail:1')
        self.app.import_text('Mail', 'two', 'outlook:mail:1')
        self.assertEqual(len(self.app.state()['documents']), 1)
        self.app.delete('documents', self.app.state()['documents'][0]['id'])
        self.assertEqual(self.app.state()['documents'], [])

    def test_no_cloud_models(self):
        with self.assertRaises(ValueError):
            self.app.settings('qwen3:cloud', [])
        with self.assertRaises(ValueError):
            self.app.settings('https://example.com', [])


class HTTPTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.server = Server(0, self.temp.name)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = 'http://127.0.0.1:' + str(self.server.server_port)

    def tearDown(self):
        self.server.shutdown(); self.server.server_close(); self.thread.join(); self.temp.cleanup()

    def request(self, path, data=None, headers=None):
        return urllib.request.urlopen(urllib.request.Request(self.base + path, data=None if data is None else json.dumps(data).encode(), headers=headers or {}))

    def test_auth_and_origin(self):
        with self.assertRaises(urllib.error.HTTPError) as err:
            self.request('/api/state')
        self.assertEqual(err.exception.code, 401)
        with self.assertRaises(urllib.error.HTTPError) as err:
            self.request('/api/memory', {'body':'bad'}, {'X-Pybe-Token':self.server.token, 'Origin':'https://evil.example'})
        self.assertEqual(err.exception.code, 403)
        with self.request('/api/state', headers={'X-Pybe-Token':self.server.token}) as response:
            self.assertIn('documents', json.load(response))
        with self.assertRaises(urllib.error.HTTPError) as err:
            self.request('/', headers={'Host':'evil.example'})
        self.assertEqual(err.exception.code, 403)

    def test_import_memory_and_static(self):
        headers = {'X-Pybe-Token':self.server.token}
        with self.request('/api/import', {'title':'Test', 'body':'Transcript'}, headers) as r:
            self.assertTrue(json.load(r)['ok'])
        with self.request('/api/memory', {'body':'Keep it brief'}, headers) as r:
            self.assertTrue(json.load(r)['ok'])
        with self.request('/') as r:
            self.assertIn(b'What are we working on?', r.read())
            self.assertIn("frame-ancestors 'none'", r.headers['Content-Security-Policy'])


if __name__ == '__main__':
    unittest.main()
