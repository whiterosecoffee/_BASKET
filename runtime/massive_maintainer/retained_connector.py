"""Retained Massive connector CSV: structural observations, never REST qualification.

Adapts runtime/ticker_data.py CSV column contract without float coercion or
fabricated REST status. Uses archive_refresh publication/lock/CAS/recovery.
"""
import csv
import io
from datetime import datetime
from decimal import Decimal, InvalidOperation
from .archive_refresh import bounds, parse, decimal_json, economic
from .archive_qc import decimal_number
from .maintain import symbol, normalize, digest, encode, immutable, now

SCHEMA = 'fetch.retained-connector@1'
PROFILE = 'massive-connector-csv'
ELIGIBILITY = {'historical_structural': True, 'qualified_current': False,
               'cross_basis_comparable': False, 'point_in_time_verified': False,
               'provider_attested': False}


def rows_from_csv(raw, ticker, start, end, cutoff, basis):
    symbol(ticker)
    day = bounds(start, end, cutoff)
    if basis != 'unadjusted':
        raise ValueError('retained profile requires explicit unadjusted basis')
    reader = csv.DictReader(io.StringIO(raw.decode('utf-8')))
    if reader.fieldnames != ['v','vw','o','c','h','l','t','n']:
        raise ValueError('unexpected connector columns')
    rows = []
    seen = set()
    for fields in reader:
        if None in fields or any(v is None for v in fields.values()):
            raise ValueError('incomplete connector row')
        if not fields['t'].isdigit() or not fields['n'].isdigit():
            raise ValueError('integer timestamp/count required')
        t = int(fields['t'])
        if t % 60000 or not start <= t <= end or t in seen:
            raise ValueError('timestamp range or duplicate')
        if rows and t <= rows[-1]['t']:
            raise ValueError('connector order')
        try:
            if any(not Decimal(fields[k]).is_finite() for k in ('v','vw','o','c','h','l')):
                raise ValueError('nonfinite connector value')
            values = {k: decimal_number(fields[k]) for k in ('v','vw','o','c','h','l')}
        except InvalidOperation:
            raise ValueError('invalid connector decimal') from None
        n = normalize(dict(values,t=t,n=int(fields['n'])),ticker,day)
        # normalize is reused only for numeric/OHLC validation; replace its REST basis.
        n['adjustment'] = basis
        rows.append(n)
        seen.add(t)
    if not rows:
        raise ValueError('empty connector response does not establish coverage')
    return rows


def build(raw, *, ticker, start, end, cutoff, basis, source_ref, retrieved_at,
          authorization_ref, expected_raw_sha256, correction_ref=None):
    if not source_ref or not authorization_ref or digest(raw) != expected_raw_sha256:
        raise ValueError('source hash and explicit admission required')
    dt = datetime.fromisoformat(retrieved_at.replace('Z','+00:00'))
    if dt.tzinfo is None or int(dt.timestamp()*1000) < cutoff:
        raise ValueError('retrieval must follow completed cutoff')
    rows = rows_from_csv(raw,ticker,start,end,cutoff,basis)
    return dict(schema=SCHEMA,source_profile=PROFILE,ticker=ticker,start_t=start,end_t=end,
                cutoff=cutoff,adjustment=basis,raw_sha256=digest(raw),source_ref=source_ref,
                authorization_ref=authorization_ref,correction_ref=correction_ref,
                retrieved_at=retrieved_at,captured_at=retrieved_at,available_at=None,
                source_status=None,pagination_complete=None,identity=None,
                identity_basis='ticker asserted by retained source request; dated identity unknown',
                eligibility=ELIGIBILITY.copy(),rows=rows,
                missing_minutes=[t for t in range(start,end+1,60000) if t not in {r['t'] for r in rows}],
                gap_meaning='absent from retained CSV; trade occurrence and provider completeness unknown')


def retain(root, raw, **kwargs):
    capture = build(raw, **kwargs)
    immutable(root/'raw'/(capture['raw_sha256']+'.csv'),raw)
    immutable(root/'range-captures'/(digest(encode(capture))+'.json'),encode(capture))
    return capture


def verify(root, capture):
    if (root/'range-captures'/(digest(encode(capture))+'.json')).read_bytes() != encode(capture):
        raise ValueError('immutable retained capture changed')
    raw = (root/'raw'/(capture['raw_sha256']+'.csv')).read_bytes()
    expected = build(raw, ticker=capture['ticker'],start=capture['start_t'],end=capture['end_t'],
                     cutoff=capture['cutoff'],basis=capture['adjustment'],source_ref=capture['source_ref'],
                     retrieved_at=capture['retrieved_at'],authorization_ref=capture['authorization_ref'],
                     expected_raw_sha256=capture['raw_sha256'],correction_ref=capture['correction_ref'])
    if expected != capture:
        raise ValueError('retained capture not bound to raw/profile')
    return capture


def reconcile(original, capture, *, corrections=False):
    # Called by common publisher after verify(), under its writer lock and expected-head CAS.
    heads = {}
    other = set()
    for line in original.splitlines():
        r = parse(line)
        if r.get('ticker') != capture['ticker']:
            raise ValueError('archive ticker mismatch')
        t = r.get('t')
        if r.get('archive_schema') == SCHEMA:
            key = (t,r.get('source_profile'),r.get('adjustment'),r.get('source_ref'))
            heads[key] = r
        else:
            other.add(t)
    suffix = []
    inserted = revised = unchanged = 0
    for n in capture['rows']:
        t = n['t']
        key = (t,PROFILE,capture['adjustment'],capture['source_ref'])
        if t in other or any(k[0] == t and k != key for k in heads):
            raise ValueError('cross-profile/basis/identity overlap requires explicit reconciliation')
        values = {k:n[k] for k in ('ticker','t','n','adjustment')}
        values.update({k:Decimal(n[k]) if n[k] is not None else None for k in ('o','h','l','c','v','vw')})
        old = heads.get(key)
        if old and economic(old) == economic(values):
            unchanged += 1
            continue
        if old and (not corrections or not capture['correction_ref']):
            raise ValueError('retained revision authority required')
        identifier = digest(decimal_json({'values':values,'profile':PROFILE,'source_ref':capture['source_ref']}).encode())
        row = dict(values,archive_schema=SCHEMA,source_profile=PROFILE,source_ref=capture['source_ref'],
                   id=identifier,supersedes=old['id'] if old else None,grain='1min',
                   **{'class':'bar'},vol=values['v'],src=PROFILE,instrument_identity=None,
                   identity_basis=capture['identity_basis'],source_status=None,pagination_complete=None,
                   available_at=None,retrieved_at=capture['retrieved_at'],ingested_at=now(),
                   source_capture_sha256=digest(encode(capture)),source_raw_sha256=capture['raw_sha256'],
                   eligibility=ELIGIBILITY.copy(),qualification='structural_retained_connector_only',
                   density_eligible=values['vw'] is not None and values['l']<=values['vw']<=values['h'])
        suffix.append(row)
        heads[key] = row
        if old: revised += 1
        else: inserted += 1
    return original+b''.join((decimal_json(r)+'\n').encode() for r in suffix),dict(
        inserted=inserted,revised=revised,unchanged=unchanged,
        density_exclusions=sum(not r['density_eligible'] for r in suffix))
