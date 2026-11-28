import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from pybe.core import Assistant
from pybe.dependencies import Dependencies
from pybe.yogurt import Yogurt


class SetupTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.app = Assistant(self.temp.name)
        self.dependencies = Dependencies(self.app)

    @patch('pybe.dependencies.webview2_available', return_value=True)
    @patch('pybe.dependencies.app_path', return_value=None)
    @patch('pybe.dependencies.request_json', side_effect=OSError('offline'))
    def test_missing_ollama_and_model(self, *_):
        with patch('pybe.dependencies.profile_dir', return_value=Path(self.temp.name)):
            result = self.dependencies.status()
        self.assertFalse(result['ready'])
        self.assertFalse(result['apps']['ollama']['installed'])
        self.assertIn('ollama.com', result['apps']['ollama']['url'])
        self.assertIn('FrigadeHQ/yogurt', result['apps']['yogurt']['url'])

    @patch('pybe.dependencies.webview2_available', return_value=True)
    @patch('pybe.dependencies.app_path', return_value='/installed/app')
    @patch('pybe.dependencies.request_json', return_value={'models': [{'name':'qwen3:0.6b'}]})
    def test_ready_local_model(self, *_):
        with patch('pybe.dependencies.profile_dir', return_value=Path(self.temp.name)):
            result = self.dependencies.status()
        self.assertTrue(result['ready'])
        self.assertTrue(result['apps']['ollama']['running'])

    def test_actions_are_allowlisted(self):
        with self.assertRaises(ValueError):
            self.dependencies.open_download('https://example.com')
        with self.assertRaises(ValueError):
            self.dependencies.start('arbitrary-shell-command')
        with patch('pybe.dependencies.webbrowser.open') as opener:
            self.dependencies.open_download('yogurt')
            opener.assert_called_once_with('https://github.com/FrigadeHQ/yogurt/releases/latest')

    def test_yogurt_selected_import_is_idempotent(self):
        client = Yogurt(self.temp.name)
        with patch.object(client, 'call', side_effect=[json.dumps({'id':'one','title':'Project alpha'}), 'Alice: ship on Friday.'] * 2):
            client.import_meeting(self.app, 'one')
            client.import_meeting(self.app, 'one')
        docs = self.app.state()['documents']
        self.assertEqual(len(docs), 1)
        self.assertEqual(docs[0]['source'], 'yogurt:one')
        self.assertIn('Friday', self.app.context('ship Friday')[0])

    def test_yogurt_never_exposes_write_tools(self):
        with self.assertRaises(ValueError):
            Yogurt(self.temp.name).call('delete_meeting', {'id':'one'})

    def test_yogurt_permission_failure(self):
        client = Yogurt(self.temp.name)
        with patch.object(client, 'rpc', return_value={'isError':True,'content':[{'type':'text','text':'Enable AI apps'}]}):
            with self.assertRaisesRegex(ValueError, 'Enable AI apps'):
                client.meetings()
