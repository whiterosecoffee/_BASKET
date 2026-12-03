"""Risk-bearing invariants: chronology, censoring and denominators."""
import csv
import tempfile
import unittest
from pathlib import Path
import replay

class ReplayChecks(unittest.TestCase):
    def panel(self):
        dates=[f'2026-{1+i//28:02d}-{1+i%28:02d}' for i in range(84)]
        panel={t:{d:{'c':100+i,'h':101+i,'l':99+i} for i,d in enumerate(dates)} for t in replay.TICKERS}
        return panel,dates

    def test_features_do_not_read_future(self):
        p,d=self.panel();before=replay.features(p,d,30)
        for t in p:
            for j in range(31,len(d)):p[t][d[j]]['c']*=10
        self.assertEqual(before,replay.features(p,d,30))

    def test_censoring_boundary(self):
        p,d=self.panel()
        self.assertFalse(replay.outcomes(p,d,63,'SPY',20)['censored'])
        self.assertTrue(replay.outcomes(p,d,64,'SPY',20)['censored'])

    def test_closing_low_retest_and_barrier_order(self):
        p,d=self.panel();p['SPY'][d[30]]['c']=150
        p['SPY'][d[31]]['c']=160;p['SPY'][d[32]]['c']=95
        o=replay.outcomes(p,d,30,'SPY',5)
        self.assertTrue(o['retest']['eligible']);self.assertTrue(o['retest']['within_1pct_retest'])
        self.assertEqual(o['first_5pct_barrier'],'up')

    def test_confusion_denominators_keep_false_alarms(self):
        rows=[]
        for signal,truth in [(True,True),(True,False),(False,True),(False,False)]:
            rows.append({'features':{'arms':{'a':signal}},'outcomes':{'SPY':{'20':{'censored':False,'deep_loss':truth,'min_forward_close_return_pct':-8 if truth else -1,'retest':{'eligible':False}}}}})
        o=replay.summarize(rows,'SPY',20,'a')
        self.assertEqual([o[k] for k in ('n','tp','fp','fn','tn','alerts')],[4,1,1,1,1,2])
        self.assertEqual(o['historical_alert_hit_fraction'],.5);self.assertIsNone(o['forecast_probability'])

    def test_duplicate_input_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'x.csv';p.write_text('ticker,date,c,h,l\nSPY,2026-01-02,1,2,1\nSPY,2026-01-02,1,2,1\n')
            with self.assertRaises(ValueError):replay.read_panel(p)

    def test_unsynchronized_calendar_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'x.csv';p.write_text('ticker,date,c,h,l\nSPY,2026-01-02,1,2,1\n')
            with self.assertRaises(ValueError):replay.read_panel(p)

if __name__=='__main__':unittest.main()
