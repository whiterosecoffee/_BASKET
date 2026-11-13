"""Read-only archive QC. Reports are evidence, never rewritten market data."""
import argparse
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import time
from .decimal_candidate import ET, reject_constant
from .maintain import atomic, encode
from .relocate_legacy import resolve_archive

VERSION = 'fetch.archive-qc@1'
ROW_SCHEMA = 'legacy.minute.validation@4'


def object_fields(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError('duplicate JSON key')
        obj[key] = value
    return obj


def decimal_number(text):
    value = Decimal(text)
    if len(text) > 1024 or len(value.as_tuple().digits) > 1000 or abs(value.as_tuple().exponent) > 1000 or not -308 <= value.adjusted() <= 308:
        raise ValueError('numeric resource bound')
    return value


def integer_number(text):
    if len(text) > 1000:
        raise ValueError('numeric resource bound')
    return int(text)


def signature(path):
    st = path.stat()
    return [str(path.resolve()), st.st_size, st.st_mtime_ns, st.st_ctime_ns]


def canonical(value):
    if type(value) in (int, Decimal):
        text = format(Decimal(value), 'f')
        if '.' in text:
            text = text.rstrip('0').rstrip('.')
        return ['number', text if Decimal(value) else '0']
    if isinstance(value, dict):
        return {k: canonical(v) for k, v in sorted(value.items())}
    if isinstance(value, list):
        return [canonical(v) for v in value]
    return [type(value).__name__, value]


def validate(row, ticker):
    if not isinstance(row, dict):
        raise ValueError('schema')
    if row.get('ticker') != ticker:
        raise ValueError('ticker_identity')
    if row.get('grain') not in ('1min', '1m'):
        raise ValueError('grain')
    if row.get('class', 'bar') not in ('bar', 'moment'):
        raise ValueError('record_class')
    t = row.get('t')
    if type(t) is not int or t % 60000:
        raise ValueError('timestamp')
    try:
        utc = datetime.fromtimestamp(t // 1000, timezone.utc)
        # Supported millisecond epoch domain; not inference of market-open days.
        if not 2000 <= utc.year <= 2100:
            raise ValueError('timestamp')
        if 'ts' in row:
            ts = datetime.fromisoformat(row['ts'].replace('Z', '+00:00'))
            if ts.tzinfo is None or ts != utc:
                raise ValueError('timestamp')
    except (ValueError, TypeError, AttributeError, OverflowError, OSError):
        raise ValueError('timestamp') from None
    volume = row.get('vol', row.get('v'))
    if 'vol' in row and 'v' in row and row['vol'] != row['v']:
        raise ValueError('volume_alias_conflict')
    ohlc = [row.get(k) for k in ('o', 'h', 'l', 'c')]
    is_bar = row.get('class', 'bar') == 'bar'
    has_ohlc = is_bar or any(v is not None for v in ohlc)
    values = ([*ohlc] if has_ohlc else [row.get('px')]) + [volume]
    values += [row[k] for k in ('vw', 'px', 'n') if row.get(k) is not None]
    if any(type(v) not in (int, Decimal) or not Decimal(v).is_finite() or v < 0 for v in values):
        raise ValueError('numeric')
    if row.get('n') is not None and Decimal(row['n']) != Decimal(row['n']).to_integral_value():
        raise ValueError('trade_count')
    if has_ohlc and (row['l'] > min(row['o'], row['c']) or row['h'] < max(row['o'], row['c']) or row['l'] > row['h']):
        raise ValueError('ohlc')
    return t, utc.astimezone(ET), volume


def inventory(manifest):
    obj = json.loads(manifest.read_bytes())
    rows = []
    for ticker in sorted(obj['files']):
        try:
            route = resolve_archive(manifest, ticker, verify_bytes=False)
            rows.append(dict(route, admission='metadata_only', byte_hash_rechecked=False))
        except (ValueError, KeyError, OSError) as exc:
            rows.append({'ticker': ticker, 'admission': 'blocked', 'reason': str(exc)})
    return {'schema': VERSION, 'tier': 'roster_metadata', 'files': rows,
            'count': len(rows), 'deep_scans': 0}


def scan(path, ticker, expected_sha256, cache_dir, *, max_records=None,
         interval=None, user_source='Massive', force=False):
    """Cache trusts unchanged filesystem metadata after a prior full byte hash.

    force=True re-reads bytes. Neither mode authenticates source provenance.
    interval is inclusive UTC epoch-ms starts; absence never means no trades.
    """
    if not isinstance(ticker, str) or not ticker:
        raise ValueError('ticker required')
    if not isinstance(expected_sha256, str) or len(expected_sha256) != 64 or any(c not in '0123456789abcdef' for c in expected_sha256):
        raise ValueError('expected SHA256 required')
    if max_records is not None and (type(max_records) is not int or max_records <= 0):
        raise ValueError('positive record limit required')
    if interval is not None and (len(interval) != 2 or any(type(x) is not int or x % 60000 for x in interval) or interval[0] > interval[1]):
        raise ValueError('inclusive minute interval required')
    if path.resolve().is_relative_to(cache_dir.resolve()):
        raise ValueError('cache must be separate from input archive')
    bundle = {name: hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest()
              for name in ('archive_qc.py', 'decimal_candidate.py', 'maintain.py', 'relocate_legacy.py')}
    settings = {'schema': VERSION, 'implementation_sha256': bundle, 'version': VERSION, 'row_schema': ROW_SCHEMA, 'sha256': expected_sha256,
                'ticker': ticker, 'max_records': max_records, 'interval': interval,
                'user_asserted_source': user_source}
    key = hashlib.sha256(encode(settings)).hexdigest()
    cache = cache_dir / (key + '.json')
    before = signature(path)
    if cache.exists() and not force:
        prior = json.loads(cache.read_bytes())
        if prior['input_signature'] == before and prior['input_sha256'] == expected_sha256 and prior['input_unchanged']:
            return dict(prior, execution={'cache_hit': True, 'records_parsed_this_run': 0,
                        'byte_hash_rechecked': False, 'basis': 'prior hash plus unchanged size/mtime/ctime/path'})
    started = time.perf_counter()
    digest = hashlib.sha256()
    seen = {}; conflicts = set(); days = {}; anomalies = Counter(); samples = []
    sources = Counter(); adjustments = Counter(); classes = Counter(); valid = inspected = total = duplicates = 0
    fractional = 0; first_fractional = None; first_t = last_t = previous = None; out_of_order = 0
    def anomaly(reason, line, raw):
        anomalies[reason] += 1
        if len(samples) < 25:
            samples.append({'line': line, 'reason': reason, 'raw_line_sha256': hashlib.sha256(raw).hexdigest()})
    with path.open('rb') as stream:
        for total, raw in enumerate(stream, 1):
            digest.update(raw)
            if max_records is not None and inspected >= max_records:
                continue
            inspected += 1
            try:
                row = json.loads(raw, parse_float=decimal_number, parse_int=integer_number,
                                 parse_constant=reject_constant, object_pairs_hook=object_fields)
                t, local, volume = validate(row, ticker)
                fingerprint = hashlib.sha256(encode(canonical(row))).digest()
                valid += 1
                if t in seen:
                    if seen[t] == fingerprint:
                        duplicates += 1
                        anomaly('duplicate', total, raw)
                    else:
                        conflicts.add(t)
                        anomaly('conflicting_timestamp', total, raw)
                else:
                    seen[t] = fingerprint
                if previous is not None and t < previous:
                    out_of_order += 1
                previous = t
                first_t = t if first_t is None else min(first_t, t)
                last_t = t if last_t is None else max(last_t, t)
                minute = local.hour * 60 + local.minute
                session = 'PRE' if 240 <= minute < 570 else 'RTH' if 570 <= minute < 960 else 'AH' if 960 <= minute < 1200 else 'outside_named_windows'
                day = days.setdefault(local.date().isoformat(), {'unique': set(), 'sessions': {}})
                day['unique'].add(t)
                day['sessions'].setdefault(session, set()).add(t)
                classes[str(row.get('class', 'absent'))] += 1
                sources[str(row.get('src', 'absent'))] += 1
                adjustments[str(row.get('adjusted', 'absent'))] += 1
                if Decimal(volume) != Decimal(volume).to_integral_value():
                    fractional += 1
                    if first_fractional is None:
                        first_fractional = str(volume)
            except (ValueError, TypeError, KeyError, ArithmeticError, OverflowError, OSError) as exc:
                reason = str(exc) if str(exc) in {'schema','ticker_identity','grain','record_class','timestamp','volume_alias_conflict','numeric','trade_count','ohlc'} else 'parse_or_schema'
                anomaly(reason, total, raw)
    after = signature(path)
    actual_hash = digest.hexdigest()
    complete = inspected == total
    stable = before == after
    hash_match = actual_hash == expected_sha256
    invalid = inspected - valid
    coverage = None
    if interval is not None:
        a, b = interval; expected = (b-a)//60000+1
        observed = sum(a <= t <= b for t in seen if t not in conflicts)
        coverage = {'start_t': a, 'end_t': b, 'requested_minutes': expected,
                    'unconflicted_observed_minutes': observed, 'unobserved_minutes': expected-observed,
                    'status': 'observed_all_requested_minutes' if complete and observed == expected else 'unresolved',
                    'absence_meaning': 'unknown; not inferred no-trade, closure or vendor gap'}
    report = dict(settings, input_signature=before, input_sha256=actual_hash,
        input_unchanged=stable, expected_hash_matches=hash_match,
        scan_complete=complete, total_lines=total, inspected_records=inspected,
        uninspected_records=total-inspected, valid_records=valid, invalid_records=invalid,
        record_class_counts=dict(classes), record_class_policy='bar requires OHLC; moment permits price/volume with null OHLC; labels preserved, no OHLC fabrication',
        unique_timestamps=len(seen), duplicate_records=duplicates,
        conflicting_timestamps=len(conflicts), out_of_order_records=out_of_order,
        first_t=first_t, last_t=last_t, anomalies=dict(anomalies), quarantine_samples=samples,
        quarantine_mode='diagnostics only; original bytes retained; no repair or extraction',
        decimal_validation={'float_coercions': 0, 'fractional_volume_records': fractional,
                            'first_fractional_volume_exact': first_fractional},
        provenance={'user_asserted_source': user_source, 'artifact_src_counts': dict(sources),
                    'provider_attested': False, 'artifact_adjusted_fields': dict(adjustments),
                    'adjustment_basis': 'unknown; no authoritative vintage binding supplied'},
        per_date={d: {'unique_minutes': len(v['unique']),
                     'first_t': min(v['unique']), 'last_t': max(v['unique']),
                     'session_observed_minutes': {s: len(ts) for s,ts in v['sessions'].items()}}
                  for d,v in sorted(days.items())},
        session_basis={'timezone': 'America/New_York', 'calendar_verified': False,
                       'classification': 'clock windows only; no open-session inference'},
        requested_interval=coverage,
        tiers={'T0_provenance': 'user assertion plus artifact labels; no provider attestation',
               'T1_structure': 'complete' if complete and stable and hash_match else 'partial_or_unbound',
               'T2_conflicts': 'diagnostics; no vintage chosen',
               'T3_coverage': 'observed minutes and clock sessions; calendar unverified',
               'T4_purpose': 'inspection only; qualification remains separate'},
        eligibility={'historical_inspection': 'available_with_diagnostics' if stable and hash_match and valid else 'blocked',
                     'qualified_historical': False, 'historical_interval': False,
                     'as_of': False, 'latest_complete': False,
                     'blockers': ['unknown adjustment/vintage/identity continuity evidence',
                                  'QC report is not qualified resolver publication'],
                     'wall_clock_expiry': False},
        execution={'cache_hit': False, 'records_parsed_this_run': inspected,
                   'byte_hash_rechecked': True, 'elapsed_seconds': time.perf_counter()-started})
    atomic(cache, encode(report))
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--manifest', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--ticker')
    p.add_argument('--cache-dir', type=Path)
    p.add_argument('--max-records', type=int)
    p.add_argument('--force', action='store_true')
    a = p.parse_args()
    manifest_obj = json.loads(a.manifest.read_bytes())
    protected = {a.manifest.resolve()}
    for entry in manifest_obj['files'].values():
        for field in ('source', 'staging', 'target'):
            if entry.get(field): protected.add(Path(entry[field]).resolve())
    for destination in (a.output, a.cache_dir):
        if destination is not None and (destination.resolve() in protected or destination.resolve().is_relative_to(Path(manifest_obj['root']).resolve())):
            p.error('reports/cache must be outside all input paths and archive root')
    if a.output.exists():
        prior = json.loads(a.output.read_bytes())
        if prior.get('schema', prior.get('version')) != VERSION:
            p.error('refuse replacing non-QC output')
    if a.ticker:
        if a.cache_dir is None:
            p.error('--cache-dir required for requested scan')
        route = resolve_archive(a.manifest, a.ticker, verify_bytes=False)
        result = scan(Path(route['path']), a.ticker, route['sha256'], a.cache_dir,
                      max_records=a.max_records, force=a.force)
    else:
        result = inventory(a.manifest)
    atomic(a.output, encode(result))
    print(json.dumps({'output': str(a.output), 'schema': VERSION,
                      'execution': result.get('execution'), 'count': result.get('count')}))


if __name__ == '__main__':
    main()
