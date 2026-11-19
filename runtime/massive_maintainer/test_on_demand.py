import unittest
from . import test_archive_refresh as fixtures
from . import on_demand as d
from .maintain import digest,read

class OnDemandTests(unittest.TestCase):
    setUp=fixtures.ArchiveRefreshTests.setUp
    permit=fixtures.ArchiveRefreshTests.permit
    def test_new_read_checks_source_and_same_id_replays_ack(self):
        client=fixtures.Fake(self.authority);client.calls=0
        oldget=client.get
        def get(path):
            client.calls+=1
            return oldget(path)
        client.get=get
        permit=self.permit();head=digest(self.original)
        r=d.update_before_read(self.authority,client,permit,self.archive,self.manifest,head,read_id='read1')
        self.assertEqual(client.calls,2);self.assertEqual(r['status'],'source_checked_local_readback')
        again=d.update_before_read(self.authority,client,permit,self.archive,self.manifest,head,read_id='read1')
        self.assertTrue(again['acknowledgment_replay']);self.assertEqual(client.calls,2)
        from . import archive_refresh as a
        fresh=a.admit([{'path':str(self.archive),'sha256':r['sha256']}],'NVDA',fixtures.T,fixtures.T,fixtures.T+60000,'user','scope',correction_ref='recheck-returned-observation')
        newer=d.update_before_read(self.authority,client,fresh,self.archive,self.manifest,r['sha256'],read_id='read2')
        self.assertEqual(client.calls,4);self.assertEqual(newer['result']['unchanged'],1)
        # Same-ID scope substitution cannot be treated as a retry.
        with self.assertRaises(ValueError):
            d.update_before_read(self.authority,client,dict(permit,cutoff=permit['cutoff']+60000),self.archive,self.manifest,head,read_id='read1')
    def test_failure_durable_and_not_current(self):
        client=fixtures.Fake(self.authority);client.calls=0
        client.get=lambda _: (_ for _ in ()).throw(RuntimeError('transport failed'))
        with self.assertRaises(RuntimeError):
            d.update_before_read(self.authority,client,self.permit(),self.archive,self.manifest,digest(self.original),read_id='failure')
        r=read(next((self.authority/'receipts').glob('update-before-read-*')))
        self.assertEqual(r['status'],'failed');self.assertFalse(r['canonical_current'])
        self.assertEqual(self.archive.read_bytes(),self.original)
    def test_invalid_id_does_not_fetch(self):
        client=fixtures.Fake(self.authority);client.calls=0
        with self.assertRaises(ValueError):
            d.update_before_read(self.authority,client,self.permit(),self.archive,self.manifest,digest(self.original),read_id='')
        self.assertEqual(client.paths,[])
