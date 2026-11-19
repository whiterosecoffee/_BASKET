import io,json,tempfile,unittest,urllib.error
from pathlib import Path
from unittest.mock import patch
from .maintain import Massive,digest

class HttpEvidenceTests(unittest.TestCase):
    def test_denied_body_retained_before_failure(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);key=root/'key';key.write_text('synthetic-private-key')
            raw=b'{"status":"NOT_AUTHORIZED"}'
            error=urllib.error.HTTPError('https://api.massive.com/fixture',403,'denied',{},io.BytesIO(raw))
            with patch('urllib.request.urlopen',side_effect=error),self.assertRaises(RuntimeError):
                Massive(root,key).get('/fixture')
            self.assertEqual((root/'raw'/(digest(raw)+'.http')).read_bytes(),raw)
            receipt=json.loads(next((root/'raw-receipts').glob('*.json')).read_bytes())
            self.assertEqual(receipt['http_status'],403)
            self.assertNotIn('synthetic-private-key',json.dumps(receipt))
            self.assertTrue(list((root/'quarantine').glob('*.json')))
    def test_reflected_credential_not_persisted(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);key=root/'key';key.write_text('synthetic-private-key')
            error=urllib.error.HTTPError('https://api.massive.com/fixture',403,'denied',{},io.BytesIO(b'synthetic-private-key'))
            with patch('urllib.request.urlopen',side_effect=error),self.assertRaises(ValueError):
                Massive(root,key).get('/fixture')
            self.assertFalse((root/'raw').exists())
