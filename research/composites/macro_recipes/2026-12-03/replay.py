"""Exploratory, close-only macro-proxy replay. Standard library; no network."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
from statistics import median

TICKERS = ('SPY', 'QQQ', 'SMH', 'IWM', 'RSP', 'TLT', 'HYG', 'UUP', 'USO')
THRESHOLDS = {'SPY': -5, 'QQQ': -8, 'SMH': -12}
CONFIG = {
    'version': '0.1.0', 'declared_on': '2026-12-03',
    'lookback_sessions': 20, 'outcome_sessions': [5, 20, 60],
    'primary_grid_stride': 20, 'retest_lookback': 60,
    'rebound_required_pct': 5, 'retest_tolerance_pct': 1,
    'oil_20d_gte_pct': 10, 'duration_20d_lte_pct': -3,
    'dollar_20d_gte_pct': 2, 'breadth_ratio_20d_lte_pct': -2,
    'semis_ratio_20d_lte_pct': -5,
    'warning': 'Rules declared after observing this year; retrospective exploration, not prospective or held-out validation.'
}

def pct(a, b):
    return 100 * (a / b - 1)

def read_panel(path):
    raw = Path(path).read_bytes()
    panel = {t: {} for t in TICKERS}
    for row in csv.DictReader(raw.decode().splitlines()):
        t, d = row['ticker'], row['date']
        if t not in panel or d in panel[t]:
            raise ValueError('Unknown ticker or duplicate ticker/date')
        values = {k: float(row[k]) for k in ('c', 'h', 'l')}
        if any(not math.isfinite(v) or v <= 0 for v in values.values()):
            raise ValueError('Nonpositive or nonfinite input')
        if not values['l'] <= values['c'] <= values['h']:
            raise ValueError('Close outside daily range')
        panel[t][d] = values
    calendars = [set(panel[t]) for t in TICKERS]
    if not calendars[0] or any(c != calendars[0] for c in calendars):
        raise ValueError('Empty or unsynchronized daily calendars')
    dates = sorted(calendars[0])
    return panel, dates, hashlib.sha256(raw).hexdigest()

def features(panel, dates, i):
    d, old = dates[i], dates[i-20]
    r = {t: pct(panel[t][d]['c'], panel[t][old]['c']) for t in TICKERS}
    ratio = lambda a, b: pct(panel[a][d]['c']/panel[b][d]['c'], panel[a][old]['c']/panel[b][old]['c'])
    breadth, leadership = ratio('RSP', 'SPY'), ratio('SMH', 'QQQ')
    bits = {'oil_shock': r['USO'] >= 10, 'duration_selloff': r['TLT'] <= -3,
            'dollar_squeeze': r['UUP'] >= 2, 'narrowing_breadth': breadth <= -2,
            'semis_lag': leadership <= -5}
    macro_count = sum(bits[k] for k in ('oil_shock', 'duration_selloff', 'dollar_squeeze'))
    shorter = {str(h): {t:pct(panel[t][d]['c'],panel[t][dates[i-h]]['c']) for t in TICKERS} for h in (1,5)}
    return {'date': d, 'returns_shorter_windows_pct':shorter,'returns_20d_pct': r, 'rsp_spy_20d_pct': breadth,
            'smh_qqq_20d_pct': leadership, 'bits': bits, 'macro_count': macro_count,
            'recipe': '+'.join(k for k,v in bits.items() if v) or 'no_flag',
            'arms': {'macro_only': macro_count >= 2,
                     'macro_plus_confirmation': macro_count >= 2 and (bits['narrowing_breadth'] or bits['semis_lag']),
                     'market_confirmation_only': bits['narrowing_breadth'] or bits['semis_lag']}}

def outcomes(panel, dates, i, ticker, horizon):
    if i+horizon >= len(dates):
        return {'censored': True}
    base = panel[ticker][dates[i]]['c']
    future = [panel[ticker][dates[j]]['c'] for j in range(i+1, i+horizon+1)]
    result = {'censored': False, 'min_forward_close_return_pct': min(pct(x,base) for x in future),
              'max_forward_close_return_pct': max(pct(x,base) for x in future),
              'terminal_close_return_pct': pct(future[-1],base)}
    result['deep_loss'] = result['min_forward_close_return_pct'] <= THRESHOLDS[ticker]
    past = dates[max(0,i-59):i+1]
    low_date = min(past, key=lambda d:panel[ticker][d]['c'])
    low = panel[ticker][low_date]['c']
    eligible = pct(base,low) >= 5
    result['retest'] = {'eligible': eligible, 'prior_60_session_low_date': low_date,
                        'prior_low_close': low, 'within_1pct_retest': min(future) <= low*1.01 if eligible else None}
    up = next((j+1 for j,x in enumerate(future) if pct(x,base)>=5), None)
    down = next((j+1 for j,x in enumerate(future) if pct(x,base)<=-5), None)
    result['first_5pct_barrier'] = 'up' if up and (not down or up<down) else 'down' if down else 'neither'
    return result

def episodes(panel, dates, ticker):
    output, peak_i, active = [], 0, None
    for i,d in enumerate(dates):
        c, peak = panel[ticker][d]['c'], panel[ticker][dates[peak_i]]['c']
        if c >= peak:
            if active:
                active['recovered_date'] = d
                output.append(active)
                active = None
            peak_i = i
        elif d >= '2026-01-01':
            dd = pct(c,peak)
            if active is None:
                active = {'peak_date': dates[peak_i], 'peak_close': peak,
                          'trough_date': d, 'trough_close': c, 'drawdown_pct': dd,
                          'first_3pct_breach': None, 'recovered_date': None}
            if dd < active['drawdown_pct']:
                active.update(trough_date=d, trough_close=c, drawdown_pct=dd)
            if dd <= -3 and active['first_3pct_breach'] is None:
                active['first_3pct_breach'] = d
    if active: output.append(active)
    minimum = {'SPY':-3,'QQQ':-5,'SMH':-10}[ticker]
    output = [e for e in output if e['drawdown_pct'] <= minimum]
    for e in output:
        ti = dates.index(e['trough_date'])
        e['relief_from_trough_pct'] = {}
        for h in (5,20,60):
            e['relief_from_trough_pct'][str(h)] = pct(panel[ticker][dates[ti+h]]['c'],e['trough_close']) if ti+h<len(dates) else None
        bi = dates.index(e['first_3pct_breach'])
        e['recipe_at_first_3pct_breach'] = features(panel,dates,bi) if bi>=20 else None
        e['recipe_at_trough_retrospective'] = features(panel,dates,ti) if ti>=20 else None
        e['warning'] = 'Peak/trough/relief identification uses hindsight; these fields never enter predictors.'
    return output

def summarize(rows, ticker, horizon, arm):
    eligible = [r for r in rows if not r['outcomes'][ticker][str(horizon)]['censored']]
    tp=fp=fn=tn=0
    for r in eligible:
        predicted = r['features']['arms'][arm]
        actual = r['outcomes'][ticker][str(horizon)]['deep_loss']
        tp+=predicted and actual; fp+=predicted and not actual
        fn+=not predicted and actual; tn+=not predicted and not actual
    alerts=[r for r in eligible if r['features']['arms'][arm]]
    re=[r for r in alerts if r['outcomes'][ticker][str(horizon)]['retest']['eligible']]
    return {'ticker':ticker,'horizon':horizon,'arm':arm,'n':len(eligible), 'censored':len(rows)-len(eligible),
            'tp':tp,'fp':fp,'fn':fn,'tn':tn,'alerts':len(alerts),
            'historical_alert_hit_fraction':tp/len(alerts) if alerts else None,
            'historical_unconditional_hit_fraction':(tp+fn)/len(eligible) if eligible else None,
            'recall':tp/(tp+fn) if tp+fn else None,
            'median_forward_min_close_return_on_alert_pct':median(r['outcomes'][ticker][str(horizon)]['min_forward_close_return_pct'] for r in alerts) if alerts else None,
            'retest_eligible_alerts':len(re),
            'retest_hits':sum(r['outcomes'][ticker][str(horizon)]['retest']['within_1pct_retest'] for r in re),
            'forecast_probability':None}

def run(path):
    panel,dates,digest=read_panel(path)
    indices=[i for i,d in enumerate(dates) if d>='2026-01-01' and i>=20]
    rows=[]
    for i in indices:
        rows.append({'date':dates[i], 'features':features(panel,dates,i),
                     'outcomes':{t:{str(h):outcomes(panel,dates,i,t,h) for h in (5,20,60)} for t in THRESHOLDS}})
    grid=rows[::20]
    summaries={}
    for name,sample in [('primary_fixed_calendar_grid',grid),('secondary_overlapping_daily',rows)]:
        summaries[name]=[summarize(sample,t,h,a) for t in THRESHOLDS for h in (5,20,60)
                         for a in ('macro_only','macro_plus_confirmation','market_confirmation_only')]
    retests={}
    for t in THRESHOLDS:
        last=panel[t][dates[-1]]['c']; lowdate=min(dates[-60:],key=lambda d:panel[t][d]['c'])
        peakdate=max(dates,key=lambda d:panel[t][d]['c'])
        retests[t]={'last_completed_close':last,'as_of':dates[-1], 'prior_60_session_low_date':lowdate,
                    'prior_low_close':panel[t][lowdate]['c'], 'return_to_prior_low_pct':pct(panel[t][lowdate]['c'],last),
                    'peak_date_in_fetched_window':peakdate,'drawdown_from_peak_pct':pct(last,panel[t][peakdate]['c'])}
    return {'model_version':'0.1.0','input_sha256':digest,'tickers':list(TICKERS),
            'input_rows':len(dates)*len(TICKERS),'sessions_per_ticker':len(dates),
            'evaluation_sessions':len(rows),'input_from':dates[0],'input_to':dates[-1],
            'config':CONFIG,'primary_grid_dates':[r['date'] for r in grid],
            'thresholds_deep_loss_pct':THRESHOLDS,
            'limitations':['Not held out: provisional thresholds declared after the evaluated year.',
                          'Daily windows overlap; grid removes within-ticker overlap at 20 sessions only, not at 60.',
                          'Tickers share macro episodes; never pool as independent trials.',
                          'Split-adjusted price returns exclude distributions; bond ETF income/roll effects confound proxies.',
                          'No causal attribution or calibrated probability; vintage and corporate action checks remain pending.',
                          'Close-only outcomes omit intraday extremes; no tradable P&L or next-open fills modeled.'],
            'current_completed_session_features':rows[-1]['features'],
            'retest_anchors':retests,'major_episodes':{t:episodes(panel,dates,t) for t in THRESHOLDS},
            'summaries':summaries,'daily_replay':rows}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('csv');p.add_argument('output');p.add_argument('--trace-output');a=p.parse_args()
    result=run(a.csv)
    trace=result.pop('daily_replay')
    trace_bytes=(json.dumps(trace,separators=(',',':'),allow_nan=False)+'\n').encode()
    result['daily_trace_manifest']={'rows':len(trace),'sha256':hashlib.sha256(trace_bytes).hexdigest(),
                                  'published_in_git':False,'reason':'Private replay checkpoint; regenerate from approved input.'}
    if a.trace_output:Path(a.trace_output).write_bytes(trace_bytes)
    result['recipe_counts']={}
    for row in trace:
        recipe=row['features']['recipe']
        result['recipe_counts'][recipe]=result['recipe_counts'].get(recipe,0)+1
    Path(a.output).write_text(json.dumps(result,separators=(',',':'),allow_nan=False)+'\n')
    print(json.dumps({k:result[k] for k in ('input_sha256','input_rows','sessions_per_ticker','evaluation_sessions','primary_grid_dates','current_completed_session_features','retest_anchors')},indent=2))
