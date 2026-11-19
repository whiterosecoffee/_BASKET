import unittest
from . import archive_refresh as a
from . import test_archive_refresh as fixtures
from .maintain import digest, encode, immutable
T=fixtures.T

class BasisFake(fixtures.Fake):
    adjusted=False
    def get(self,path):
        body,ev=super().get(path)
        if isinstance(body.get('results'),list):
            body['adjusted']=self.adjusted
            raw=a.decimal_json(body).encode();sha=digest(raw)
            immutable(self.root/'raw'/(sha+'.json'),raw)
            ev=dict(ev,sha256=sha,path='raw/'+sha+'.json')
        return body,ev

class ArchiveBasisTests(unittest.TestCase):
    setUp=fixtures.ArchiveRefreshTests.setUp
    def permit(self,basis='unadjusted'):
        return a.admit([{'path':str(self.archive),'sha256':digest(self.archive.read_bytes())}],
                       'NVDA',T,T,T+60000,'explicit-user','fixture-scope',adjustment=basis)
    def test_unadjusted_request_raw_binding_publish_replay(self):
        fake=BasisFake(self.authority);cap=a.fetch_exact(fake,self.permit())
        self.assertIn('adjusted=false',fake.paths[-1]);self.assertEqual(cap['adjustment'],'unadjusted')
        a.verify_capture(self.authority,cap)
        result=a.publish(self.authority,self.archive,self.manifest,cap,digest(self.original))
        row=a.parse(self.archive.read_bytes().splitlines()[-1]);self.assertEqual(row['adjustment'],'unadjusted')
        again=a.publish(self.authority,self.archive,self.manifest,cap,result['sha256'])
        self.assertEqual((again['inserted'],again['unchanged']),(0,1))
    def test_wrong_response_basis_rejected(self):
        fake=BasisFake(self.authority);fake.adjusted=True
        with self.assertRaises(ValueError):a.fetch_exact(fake,self.permit())
    def test_unknown_basis_rejected(self):
        with self.assertRaises(ValueError):self.permit('unknown')
    def test_capture_basis_substitution_rejected(self):
        cap=a.fetch_exact(BasisFake(self.authority),self.permit());cap['adjustment']='split_adjusted'
        immutable(self.authority/'range-captures'/(digest(encode(cap))+'.json'),encode(cap))
        with self.assertRaises(ValueError):a.verify_capture(self.authority,cap)
    def test_cross_basis_revision_rejected(self):
        cap=a.fetch_exact(BasisFake(self.authority),self.permit())
        a.publish(self.authority,self.archive,self.manifest,cap,digest(self.original))
        changed=dict(cap,rows=[dict(cap['rows'][0],adjustment='split_adjusted')])
        with self.assertRaises(ValueError):a.reconcile(self.archive.read_bytes(),changed,corrections=True)
