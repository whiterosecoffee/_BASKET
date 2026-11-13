import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from . import archive_qc as q

class ArchiveQCTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name); self.path = self.root/'NVDA.jsonl'
        self.row = {'ticker':'NVDA','t':1725868800000,'ts':'2024-09-09T08:00:00Z',
                    'grain':'1min','o':10,'h':11,'l':9,'c':10,'vol':100,'src':'massive-aggs-v2-1min'}
    def run_rows(self, rows=None, raw=None, **options):
        if raw is None: raw = b''.join((json.dumps(r)+'\n').encode() for r in rows)
        self.path.write_bytes(raw)
        result = q.scan(self.path,'NVDA',hashlib.sha256(raw).hexdigest(),self.root/'cache',**options)
        self.assertEqual(self.path.read_bytes(),raw)
        return result
    def test_valid_history_unknown_basis_not_expired(self):
        r=self.run_rows([self.row])
        self.assertEqual(r['eligibility']['historical_inspection'],'available_with_diagnostics')
        self.assertFalse(r['eligibility']['wall_clock_expiry'])
        self.assertFalse(r['eligibility']['qualified_historical'])
        self.assertFalse(r['provenance']['provider_attested'])
        self.assertEqual(r['provenance']['user_asserted_source'],'Massive')
    def test_bad_timestamps(self):
        for value in (True,1725840000,1725868800,1725868800001,'1725868800000',None):
            with self.subTest(value=value):
                r=self.run_rows([dict(self.row,t=value)])
                self.assertEqual(r['invalid_records'],1)
    def test_timestamp_disagreement_and_naive_time(self):
        for ts in ('2024-09-09T08:01:00Z','2024-09-09T08:00:00',None):
            r=self.run_rows([dict(self.row,ts=ts)])
            self.assertEqual(r['anomalies']['timestamp'],1)
    def test_moment_structural_validation_preserves_label(self):
        r=self.run_rows([dict(self.row,**{'class':'moment'})])
        self.assertEqual(r['valid_records'],1)
        self.assertEqual(r['record_class_counts'],{'moment':1})
        self.assertFalse(r['eligibility']['qualified_historical'])
    def test_point_price_null_ohlc_is_not_a_bar(self):
        row=dict(self.row,**{'class':'moment','px':10,'o':None,'h':None,'l':None,'c':None,'vw':None,'n':None})
        r=self.run_rows([row]);self.assertEqual(r['valid_records'],1)
        self.assertEqual(r['record_class_counts'],{'moment':1})
        r=self.run_rows([dict(row,**{'class':'bar'})]);self.assertEqual(r['invalid_records'],1)
    def test_unknown_class_diagnostic(self):
        r=self.run_rows([dict(self.row,**{'class':'trade'})])
        self.assertEqual(r['anomalies']['record_class'],1)
    def test_cache_cannot_contain_input(self):
        self.path.write_bytes(b'{}\n')
        with self.assertRaises(ValueError):
            q.scan(self.path,'NVDA','0'*64,self.root)
    def test_duplicate_json_keys_refused(self):
        raw=(json.dumps(self.row)[:-1]+',"ticker":"NVDA"}\n').encode()
        r=self.run_rows(raw=raw);self.assertEqual(r['invalid_records'],1)
    def test_exponent_resource_bound(self):
        raw=(json.dumps(self.row).replace('"vol": 100','"vol": 1e999999')+'\n').encode()
        r=self.run_rows(raw=raw);self.assertEqual(r['invalid_records'],1)
    def test_wrong_identity(self):
        r=self.run_rows([dict(self.row,ticker='AAOI')])
        self.assertEqual(r['anomalies']['ticker_identity'],1)
        self.assertEqual(r['eligibility']['historical_inspection'],'blocked')
    def test_duplicates_and_conflicts_not_repaired(self):
        r=self.run_rows([self.row,self.row,dict(self.row,vol=101)])
        self.assertEqual((r['duplicate_records'],r['conflicting_timestamps']),(1,1))
        self.assertEqual(r['unique_timestamps'],1)
    def test_decimal_exact_not_rounded(self):
        raw=(json.dumps(self.row).replace('"vol": 100','"vol": 0.12345678901234567890123456789')+'\n').encode()
        r=self.run_rows(raw=raw)
        self.assertEqual(r['decimal_validation']['first_fractional_volume_exact'],'0.12345678901234567890123456789')
        self.assertEqual(r['decimal_validation']['float_coercions'],0)
    def test_volume_alias_conflict(self):
        r=self.run_rows([dict(self.row,v=101)])
        self.assertEqual(r['anomalies']['volume_alias_conflict'],1)
    def test_missing_interval_never_no_trade(self):
        t=self.row['t'];r=self.run_rows([self.row],interval=[t,t+60000])
        self.assertEqual(r['requested_interval']['unobserved_minutes'],1)
        self.assertEqual(r['requested_interval']['status'],'unresolved')
    def test_observed_interval_is_not_qualification(self):
        t=self.row['t'];r=self.run_rows([self.row],interval=[t,t])
        self.assertEqual(r['requested_interval']['status'],'observed_all_requested_minutes')
        self.assertFalse(r['eligibility']['historical_interval'])
    def test_conflict_excluded_from_interval(self):
        t=self.row['t'];r=self.run_rows([self.row,dict(self.row,vol=101)],interval=[t,t])
        self.assertEqual(r['requested_interval']['unconflicted_observed_minutes'],0)
    def test_unchanged_cache_no_archive_read(self):
        r=self.run_rows([self.row]);digest=r['input_sha256']
        original=Path.open
        def guard(path,*args,**kw):
            if path==self.path: raise AssertionError('unchanged archive read')
            return original(path,*args,**kw)
        with patch.object(Path,'open',guard):
            again=q.scan(self.path,'NVDA',digest,self.root/'cache')
        self.assertTrue(again['execution']['cache_hit'])
        self.assertEqual(again['execution']['records_parsed_this_run'],0)
    def test_changed_input_and_hash_mismatch(self):
        r=self.run_rows([self.row]);self.path.write_bytes(b'{}\n')
        changed=q.scan(self.path,'NVDA',r['input_sha256'],self.root/'cache')
        self.assertFalse(changed['execution']['cache_hit'])
        self.assertFalse(changed['expected_hash_matches'])
        self.assertEqual(changed['eligibility']['historical_inspection'],'blocked')
    def test_partial_scan_truthful(self):
        r=self.run_rows([self.row,dict(self.row,ticker='AAOI')],max_records=1)
        self.assertFalse(r['scan_complete'])
        self.assertEqual((r['inspected_records'],r['uninspected_records']),(1,1))
        self.assertFalse(r['eligibility']['latest_complete'])
    def test_nonfinite_and_invalid_ohlc(self):
        r=self.run_rows(raw=b'{"x":NaN}\n')
        self.assertEqual(r['invalid_records'],1)
        r=self.run_rows([dict(self.row,h=8)])
        self.assertEqual(r['anomalies']['ohlc'],1)
    def test_numeric_duplicate_representation(self):
        a=json.dumps(self.row);b=a.replace('"vol": 100','"vol": 100.000')
        r=self.run_rows(raw=(a+'\n'+b+'\n').encode())
        self.assertEqual(r['duplicate_records'],1)
    def test_force_rehash(self):
        r=self.run_rows([self.row]);again=q.scan(self.path,'NVDA',r['input_sha256'],self.root/'cache',force=True)
        self.assertFalse(again['execution']['cache_hit'])
        self.assertTrue(again['execution']['byte_hash_rechecked'])

if __name__=='__main__': unittest.main()
