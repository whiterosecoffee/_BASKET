import unittest
from unittest.mock import patch
from . import archive_refresh as a, retained_connector as c
from .maintain import digest, encode, immutable
from . import test_archive_refresh as fixtures
T = fixtures.T

class RetainedConnectorTests(unittest.TestCase):
    setUp = fixtures.ArchiveRefreshTests.setUp
    def raw(self, volume='1.234567890123456789', t=T):
        return ('v,vw,o,c,h,l,t,n\n'+volume+',10.1,10,10,11,9,'+str(t)+',2\n').encode()
    def capture(self, raw=None, **changes):
        raw=raw or self.raw()
        args=dict(ticker='NVDA',start=T,end=T,cutoff=T+60000,basis='unadjusted',
                  source_ref='retained-session-fixture',retrieved_at='2026-11-17T03:00:00+00:00',
                  authorization_ref='explicit-fixture',expected_raw_sha256=digest(raw))
        args.update(changes)
        return c.retain(self.authority,raw,**args)
    def put(self, capture, **kwargs):
        return a.publish(self.authority,self.archive,self.manifest,capture,digest(self.archive.read_bytes()),**kwargs)
    def test_exact_decimal_replay_backup_and_restrictions(self):
        cap=self.capture();first=self.put(cap);data=self.archive.read_bytes()
        self.assertTrue(data.startswith(self.original));self.assertIn(b'1.234567890123456789',data)
        row=a.parse(data.splitlines()[-1]);self.assertEqual(row['adjustment'],'unadjusted')
        self.assertIsNone(row['source_status']);self.assertIsNone(row['available_at'])
        self.assertFalse(row['eligibility']['qualified_current'])
        self.assertEqual((self.authority/'archive-backups'/(digest(self.original)+'.jsonl')).read_bytes(),self.original)
        again=self.put(cap);self.assertEqual((again['inserted'],again['unchanged']),(0,1))
        self.assertEqual(first['sha256'],again['sha256'])
    def test_wrong_hash_basis_and_cutoff_rejected(self):
        for args in [dict(expected_raw_sha256='0'*64),dict(basis='split_adjusted'),dict(cutoff=T)]:
            with self.subTest(args=args),self.assertRaises(ValueError):self.capture(**args)
    def test_malformed_nonfinite_duplicate_and_out_of_range(self):
        for raw in [self.raw('NaN'),self.raw()+self.raw().split(b'\n',1)[1],self.raw(t=T+60000),b'bad\n']:
            with self.subTest(raw=raw),self.assertRaises(ValueError):self.capture(raw)
    def test_forged_qualification_rejected(self):
        cap=self.capture();cap['source_status']='OK'
        immutable(self.authority/'range-captures'/(digest(encode(cap))+'.json'),encode(cap))
        with self.assertRaises(ValueError):self.put(cap)
        self.assertEqual(self.archive.read_bytes(),self.original)
    def test_stale_head_rejected(self):
        cap=self.capture()
        with self.assertRaises(ValueError):a.publish(self.authority,self.archive,self.manifest,cap,'0'*64)
    def test_legacy_and_rest_overlap_rejected(self):
        cap=self.capture()
        for schema in ['legacy',a.SCHEMA]:
            original=encode(dict(ticker='NVDA',t=T,archive_schema=schema))
            with self.assertRaises(ValueError):c.reconcile(original,cap)
    def test_revision_requires_authority_and_preserves_prefix(self):
        self.put(self.capture());before=self.archive.read_bytes();new=self.capture(self.raw('2'))
        with self.assertRaises(ValueError):self.put(new)
        new=self.capture(self.raw('2'),correction_ref='explicit-correction')
        result=self.put(new,corrections=True);self.assertEqual(result['revised'],1)
        self.assertTrue(self.archive.read_bytes().startswith(before))
        rows=[a.parse(x) for x in self.archive.read_bytes().splitlines()]
        self.assertEqual(rows[-1]['supersedes'],rows[-2]['id'])
    def test_source_identity_change_rejected(self):
        self.put(self.capture());cap=self.capture(source_ref='other-identity-assertion')
        with self.assertRaises(ValueError):self.put(cap)
    def test_lock_blocks_second_writer(self):
        cap=self.capture();(self.authority/'WRITER.lock').write_text('occupied')
        with self.assertRaises(Exception):self.put(cap)
        self.assertEqual(self.archive.read_bytes(),self.original)
    def test_crash_manifest_recovery(self):
        cap=self.capture();original_atomic=a.atomic
        def fail(path,data):
            if path==self.manifest:raise OSError('simulated crash')
            return original_atomic(path,data)
        with patch.object(a,'atomic',side_effect=fail),self.assertRaises(OSError):self.put(cap)
        self.assertTrue((self.authority/'archive-pending.json').exists())
        a.recover(self.authority)
        self.assertEqual(self.put(cap)['unchanged'],1)
