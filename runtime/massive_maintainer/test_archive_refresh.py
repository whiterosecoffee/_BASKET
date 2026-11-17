import json
from decimal import Decimal
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from . import archive_refresh as a
from .maintain import encode,digest,immutable,writer

T=1794834000000

class Fake:
    def __init__(self,root,rows=None,status='OK'):
        self.root=root;self.paths=[];self.last_evidence=None;self.rows=rows or [{'t':T,'o':10,'h':11,'l':9,'c':10,'v':Decimal('1.234567890123456789'),'vw':Decimal('10.1'),'n':2}];self.status=status
    def get(self,path):
        self.paths.append(path)
        if path.startswith('/v3/'):
            body={'results':{'ticker':'NVDA','market':'stocks','locale':'us','currency_name':'usd','cik':'123'}}
        else: body={'ticker':'NVDA','adjusted':True,'status':self.status,'results':self.rows}
        raw=a.decimal_json(body).encode();sha=digest(raw);immutable(self.root/'raw'/(sha+'.json'),raw)
        self.last_evidence={'sha256':sha,'path':'raw/'+sha+'.json','endpoint':path.split('?')[0],'fetched_at':'2026-11-17T00:00:00+00:00'}
        return body,self.last_evidence

class ArchiveRefreshTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
        self.authority=self.root/'authority';self.archive=self.root/'_TICKERS/NVDA/NVDA.jsonl';self.archive.parent.mkdir(parents=True)
        self.original=b'{"ticker":"NVDA","t":1725868800000,"class":"moment","px":10}\n';self.archive.write_bytes(self.original)
        self.manifest=self.root/'_TICKERS/_FETCH-placement.json'
        self.manifest.write_bytes(encode({'root':str(self.root/'_TICKERS'),'files':{'NVDA':{'path':'NVDA/NVDA.jsonl','sha256':digest(self.original),'bytes':len(self.original)}}}))
    def permit(self,start=T,end=T):
        return a.admit([{'path':str(self.archive),'sha256':digest(self.archive.read_bytes())}],'NVDA',start,end,end+60000,'user-fixture','all-retained-fixture')
    def capture(self,rows=None,status='OK'):
        return a.fetch_exact(Fake(self.authority,rows,status),self.permit())
    def test_exact_numeric_boundaries_no_day_fetch(self):
        fake=Fake(self.authority);a.fetch_exact(fake,self.permit())
        self.assertIn('/'+str(T)+'/'+str(T)+'?',fake.paths[1]);self.assertIn('?date=2026-11-16',fake.paths[0])
    def test_open_minute_rejected_before_request(self):
        with self.assertRaises(ValueError):a.bounds(T,T,T)
    def test_cross_date_rejected(self):
        with self.assertRaises(ValueError):a.bounds(T,T+86400000,T+86460000)
    def test_changed_input_rejected(self):
        permit=self.permit();self.archive.write_bytes(self.original+b'{}\n');fake=Fake(self.authority)
        with self.assertRaises(ValueError):a.fetch_exact(fake,permit)
        self.assertEqual(fake.paths,[])
    def test_existing_price_row_blocks_absence(self):
        self.archive.write_bytes(encode({'ticker':'NVDA','t':T,'class':'moment','px':10}))
        with self.assertRaises(ValueError):self.permit()
    def test_widened_response_quarantined(self):
        rows=[{'t':T+60000,'o':10,'h':11,'l':9,'c':10,'v':1}]
        with self.assertRaises(ValueError):self.capture(rows)
        self.assertTrue(list((self.authority/'quarantine').glob('*.json')))
    def test_conflicting_response_rejected(self):
        row={'t':T,'o':10,'h':11,'l':9,'c':10,'v':1}
        with self.assertRaises(ValueError):self.capture([row,dict(row,v=2)])
    def test_append_precision_retention_and_repeat(self):
        capture=self.capture();result=a.publish(self.authority,self.archive,self.manifest,capture,digest(self.original))
        self.assertEqual(result['inserted'],1);self.assertTrue(self.archive.read_bytes().startswith(self.original))
        self.assertIn(b'1.234567890123456789',self.archive.read_bytes())
        self.assertEqual((self.authority/'archive-backups'/(digest(self.original)+'.jsonl')).read_bytes(),self.original)
        again=a.publish(self.authority,self.archive,self.manifest,capture,result['sha256'])
        self.assertEqual((again['inserted'],again['revised'],again['unchanged']),(0,0,1))
    def test_revision_preserves_prefix_and_supersedes(self):
        capture=self.capture();first=a.publish(self.authority,self.archive,self.manifest,capture,digest(self.original));old=self.archive.read_bytes()
        permit=a.admit([{'path':str(self.archive),'sha256':digest(old)}],'NVDA',T,T,T+60000,'user','all-retained',correction_ref='explicit-revision-fixture')
        revised=a.fetch_exact(Fake(self.authority,[{'t':T,'o':10,'h':11,'l':9,'c':10,'v':2,'vw':Decimal('10.1'),'n':2}]),permit)
        with self.assertRaises(ValueError):a.publish(self.authority,self.archive,self.manifest,revised,first['sha256'])
        result=a.publish(self.authority,self.archive,self.manifest,revised,first['sha256'],corrections=True)
        self.assertEqual(result['revised'],1);self.assertTrue(self.archive.read_bytes().startswith(old))
        rows=[a.parse(x) for x in self.archive.read_bytes().splitlines()];self.assertEqual(rows[-1]['supersedes'],rows[-2]['id'])
    def test_vwap_outside_ohlc_retained_excluded(self):
        capture=self.capture([{'t':T,'o':10,'h':11,'l':9,'c':10,'v':1,'vw':20}])
        result=a.publish(self.authority,self.archive,self.manifest,capture,digest(self.original))
        self.assertEqual(result['density_exclusions'],1)
    def test_forged_normalized_values_do_not_match_raw(self):
        capture=self.capture();forged=dict(capture,rows=[dict(capture['rows'][0],v='99')])
        immutable(self.authority/'range-captures'/(digest(encode(forged))+'.json'),encode(forged))
        with self.assertRaises(ValueError):a.publish(self.authority,self.archive,self.manifest,forged,digest(self.original))
        self.assertEqual(self.archive.read_bytes(),self.original)
    def test_delayed_capture_remains_labeled(self):
        capture=self.capture(status='DELAYED')
        self.assertEqual(capture['source_status'],'DELAYED')
    def test_fractional_boundary_rejected(self):
        with self.assertRaises(ValueError):self.permit(start=T+1)
    def test_correction_cannot_override_legacy_moment(self):
        self.archive.write_bytes(encode({'ticker':'NVDA','t':T,'class':'moment','px':10}))
        with self.assertRaises(ValueError):
            a.admit([{'path':str(self.archive),'sha256':digest(self.archive.read_bytes())}],'NVDA',T,T,T+60000,'user','all',correction_ref='explicit')
    def test_expected_head_conflict(self):
        capture=self.capture()
        with self.assertRaises(ValueError):a.publish(self.authority,self.archive,self.manifest,capture,'0'*64)
        self.assertEqual(self.archive.read_bytes(),self.original)
    def test_raw_mutation_refused(self):
        capture=self.capture();(self.authority/capture['raw'][0]['path']).write_bytes(b'{}')
        with self.assertRaises(ValueError):a.publish(self.authority,self.archive,self.manifest,capture,digest(self.original))
    def test_lock_refuses_second_writer(self):
        capture=self.capture()
        with writer(self.authority):
            with self.assertRaises(FileExistsError):a.publish(self.authority,self.archive,self.manifest,capture,digest(self.original))
    def test_crash_after_archive_before_manifest_recovers(self):
        capture=self.capture();original_atomic=a.atomic
        def fail(path,data):
            if path==self.manifest:raise OSError('synthetic interruption')
            return original_atomic(path,data)
        with patch.object(a,'atomic',fail):
            with self.assertRaises(OSError):a.publish(self.authority,self.archive,self.manifest,capture,digest(self.original))
        self.assertTrue((self.authority/'archive-pending.json').exists())
        record=a.recover(self.authority)
        self.assertEqual(digest(self.archive.read_bytes()),record['after'])
        self.assertEqual(json.loads(self.manifest.read_bytes())['files']['NVDA']['sha256'],record['after'])

if __name__=='__main__':unittest.main()
