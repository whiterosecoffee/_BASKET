"""Exact-range capture and recoverable append-only archive materialization.

Caller supplies pinned retained inputs and explicit owner admission. No scheduler.
Legacy data remain unqualified; this does not migrate shared schemas or readers.
"""
from decimal import Decimal
from pathlib import Path
import json
import re
import urllib.parse
from .maintain import (normalize, date_of, symbol, digest, encode, atomic,
                       immutable, writer, now, quarantine_response)
from .archive_qc import object_fields, decimal_number, integer_number

SCHEMA = 'fetch.archive-refresh@1'


def parse(raw):
    return json.loads(raw, parse_float=decimal_number, parse_int=integer_number,
                      parse_constant=lambda _: (_ for _ in ()).throw(ValueError('nonfinite')),
                      object_pairs_hook=object_fields)


def decimal_json(value):
    if isinstance(value, Decimal):
        if not value.is_finite(): raise ValueError('nonfinite')
        return str(value)
    if isinstance(value, dict):
        return '{'+','.join(json.dumps(k)+':'+decimal_json(v) for k,v in sorted(value.items()))+'}'
    if isinstance(value, list): return '['+','.join(decimal_json(v) for v in value)+']'
    if type(value) is float: raise ValueError('binary float forbidden')
    return json.dumps(value, allow_nan=False)


def bounds(start, end, cutoff):
    if any(type(t) is not int or t % 60000 for t in (start,end,cutoff)):
        raise ValueError('minute boundaries required')
    day=date_of(start)
    if end<start or end-start>=86400000 or date_of(end)!=day or end+60000>cutoff:
        raise ValueError('completed single-date interval required')
    return day


def inventory_inputs(inputs, ticker, start, end):
    """Exact pinned source inventory. Unsupported records in range block absence."""
    occupied=set();pins=[];legacy_overlap=False
    if not inputs: raise ValueError('retained inventory required')
    for entry in inputs:
        path=Path(entry['path']);raw=path.read_bytes();sha=digest(raw)
        if sha!=entry['sha256']: raise ValueError('retained source changed')
        pins.append({'path':str(path.resolve()),'sha256':sha,'format':entry.get('format','jsonl')})
        if entry.get('format')=='massive_response':
            body=parse(raw)
            if body.get('ticker')!=ticker or not isinstance(body.get('results',[]),list): raise ValueError('raw inventory identity/schema')
            records=[dict(row,ticker=ticker) for row in body.get('results',[])]
        else:
            records=(parse(line) for line in raw.splitlines())
        for row in records:
            if not isinstance(row,dict) or row.get('ticker')!=ticker:
                raise ValueError('retained identity/schema unresolved')
            t=row.get('t')
            if type(t) is not int: raise ValueError('retained timestamp unresolved')
            if start<=t<=end:
                occupied.add(t)
                if row.get('archive_schema')!=SCHEMA: legacy_overlap=True
        if digest(path.read_bytes())!=sha: raise ValueError('source changed during inventory')
    return {'pins':pins,'legacy_overlap':legacy_overlap,'occupied':sorted(occupied),'ticker':ticker,'start_t':start,'end_t':end}


def admit(inputs, ticker, start, end, cutoff, authorization_ref, inventory_scope_ref, correction_ref=None, *, adjustment="split_adjusted"):
    symbol(ticker);bounds(start,end,cutoff)
    if adjustment not in ("split_adjusted", "unadjusted"): raise ValueError("unsupported adjustment basis")
    if not authorization_ref or not inventory_scope_ref:
        raise ValueError('explicit owner scope/authorization required')
    inv=inventory_inputs(inputs,ticker,start,end)
    if inv['occupied'] and (not correction_ref or inv['legacy_overlap']):
        raise ValueError('range intersects legacy data or lacks revision authority')
    return dict(inv, schema=SCHEMA, cutoff=cutoff, adjustment=adjustment, authorization_ref=authorization_ref,
                inventory_scope_ref=inventory_scope_ref, purpose='reconcile_revised' if correction_ref else 'absent_completed_observations', correction_ref=correction_ref,
                trust='owner-selected retained inventory; scope completeness is an owner assertion')


def fetch_exact(client, permit):
    ticker=permit['ticker'];start=permit['start_t'];end=permit['end_t']
    basis=permit.get('adjustment','split_adjusted')
    if basis not in ('split_adjusted','unadjusted'): raise ValueError('unsupported adjustment basis')
    adjusted=basis=='split_adjusted'
    day=bounds(start,end,permit['cutoff']);symbol(ticker)
    if permit.get('schema')!=SCHEMA or not permit.get('authorization_ref') or not permit.get('inventory_scope_ref'):
        raise ValueError('invalid admission')
    inv=inventory_inputs(permit['pins'],ticker,start,end)
    if inv['occupied'] and (permit.get('purpose')!='reconcile_revised' or not permit.get('correction_ref') or inv['legacy_overlap']):
        raise ValueError('admission invalidated by retained data')
    immutable(client.root/'range-admissions'/(digest(encode(permit))+'.json'),encode(permit))
    evidence=[]
    try:
        ref,ev=client.get('/v3/reference/tickers/'+urllib.parse.quote(ticker,safe='')+'?date='+day)
        evidence.append(ev);identity=ref.get('results',{})
        if identity.get('ticker')!=ticker or identity.get('market')!='stocks' or identity.get('locale')!='us' or str(identity.get('currency_name','')).lower()!='usd':
            raise ValueError('reference identity unsupported')
        ids={k:identity.get(k) for k in ('cik','composite_figi','share_class_figi','primary_exchange','type')}
        if not any(isinstance(ids[k],str) and ids[k].strip() for k in ('cik','composite_figi','share_class_figi')):
            raise ValueError('stable dated identity missing')
        path=f'/v2/aggs/ticker/{ticker}/range/1/minute/{start}/{end}?adjusted={str(adjusted).lower()}&sort=asc&limit=50000'
        visited=set();by_t={};statuses=[]
        while path:
            url=urllib.parse.urlsplit(path)
            if url.netloc and url.netloc!='api.massive.com': raise ValueError('pagination host')
            expected=f'/v2/aggs/ticker/{ticker}/range/1/minute/{start}/{end}'
            if url.path!=expected or path in visited or len(visited)>=10: raise ValueError('pagination scope')
            visited.add(path);body,ev=client.get(path);evidence.append(ev)
            if body.get('ticker')!=ticker or body.get('adjusted') is not adjusted or body.get('status') not in ('OK','DELAYED'):
                raise ValueError('aggregate basis/identity/status')
            statuses.append(body['status'])
            rows=body.get('results',[])
            if not isinstance(rows,list): raise ValueError('results schema')
            for row in rows:
                normalized=normalize(row,ticker,day)
                normalized['adjustment']=basis
                if not start<=normalized['t']<=end: raise ValueError('provider widened range')
                if normalized['t'] in by_t and by_t[normalized['t']]!=normalized:
                    raise ValueError('conflicting provider duplicate')
                by_t[normalized['t']]=normalized
            path=body.get('next_url')
        result={'schema':SCHEMA,'ticker':ticker,'start_t':start,'end_t':end,'cutoff':permit['cutoff'],
                'rows':[by_t[t] for t in sorted(by_t)],'raw':evidence,'identity':ids,'reference_date':day,
                'source_status':'OK' if all(s=='OK' for s in statuses) else 'DELAYED','pagination_complete':True,
                'adjustment':basis,'available_at':None,'captured_at':now(),
                'missing_minutes':[t for t in range(start,end+1,60000) if t not in by_t],
                'gap_meaning':'provider returned no aggregate; no inferred zero bar or calendar classification',
                'admission_sha256':digest(encode(permit))}
        immutable(client.root/'range-captures'/(digest(encode(result))+'.json'),encode(result))
        return result
    except Exception as exc:
        evidence.append(getattr(client,'last_evidence',None))
        quarantine_response(client.root,'exact_range_rejected',evidence,ticker,day,type(exc).__name__)
        raise


def economic(row):
    return {k:row.get(k) for k in ('ticker','t','o','h','l','c','v','vw','n','adjustment')}


def reconcile(original, capture, *, corrections=False):
    """Retain every original byte; append revisions only for this schema/basis."""
    if original and not original.endswith(b'\n'): raise ValueError('original lacks final newline')
    if capture.get("schema") == "fetch.retained-connector@1":
        from .retained_connector import reconcile as retained_reconcile
        return retained_reconcile(original, capture, corrections=corrections)
    heads={};legacy=set()
    for line in original.splitlines():
        row=parse(line);t=row.get('t')
        if row.get('archive_schema')==SCHEMA: heads[t]=row
        else: legacy.add(t)
    appended=[];inserted=revised=unchanged=0
    for normalized in capture['rows']:
        t=normalized['t'];old=heads.get(t)
        if t in legacy: raise ValueError('legacy overlap requires independent basis reconciliation')
        values={k:normalized[k] for k in ('ticker','t','n','adjustment')}
        for k in ('o','h','l','c','v','vw'):
            values[k]=Decimal(normalized[k]) if normalized[k] is not None else None
        if old and economic(old)==economic(values): unchanged+=1;continue
        if old and (not corrections or old['adjustment']!=values['adjustment'] or old['instrument_identity']!=capture['identity']):
            raise ValueError('revision authority or basis mismatch')
        identifier=digest(decimal_json({'values':values,'identity':capture['identity']}).encode())
        row=dict(values,archive_schema=SCHEMA,id=identifier,supersedes=old['id'] if old else None,
                 grain='1min',**{'class':'bar'},vol=values['v'],src='massive-exact-range',
                 instrument_identity=capture['identity'],available_at=None,ingested_at=capture['captured_at'],
                 source_capture_sha256=digest(encode(capture)),
                 density_eligible=values['vw'] is not None and values['l']<=values['vw']<=values['h'])
        appended.append(row);heads[t]=row
        if old: revised+=1
        else: inserted+=1
    suffix=b''.join((decimal_json(row)+'\n').encode() for row in appended)
    return original+suffix,{'inserted':inserted,'revised':revised,'unchanged':unchanged,
                            'density_exclusions':sum(not r['density_eligible'] for r in appended)}


def verify_capture(root, capture):
    if capture.get("schema") == "fetch.retained-connector@1":
        from .retained_connector import verify
        return verify(root, capture)
    stored=root/'range-captures'/(digest(encode(capture))+'.json')
    if not stored.is_file() or stored.read_bytes()!=encode(capture):
        raise ValueError('immutable capture absent or changed')
    if capture.get('schema')!=SCHEMA or capture.get('adjustment') not in ('split_adjusted','unadjusted') or capture.get('source_status') not in ('OK','DELAYED') or capture.get('pagination_complete') is not True:
        raise ValueError('capture qualification incomplete')
    day=bounds(capture['start_t'],capture['end_t'],capture['cutoff'])
    if not capture.get('raw') or not capture.get('identity'):
        raise ValueError('capture provenance missing')
    permit_path=root/'range-admissions'/(capture['admission_sha256']+'.json')
    permit=json.loads(permit_path.read_bytes())
    if digest(encode(permit))!=capture['admission_sha256'] or any(permit[k]!=capture[k] for k in ('ticker','start_t','end_t','cutoff')):
        raise ValueError('admission/capture binding mismatch')
    if permit.get('adjustment','split_adjusted')!=capture['adjustment']: raise ValueError('admission basis mismatch')
    adjusted=capture['adjustment']=='split_adjusted'
    reconstructed={};reference_seen=False
    for ev in capture['raw']:
        if not re.fullmatch(r'[0-9a-f]{64}',ev['sha256']): raise ValueError('raw hash invalid')
        raw=(root/'raw'/(ev['sha256']+'.json')).read_bytes()
        if digest(raw)!=ev['sha256']: raise ValueError('raw capture changed')
        body=parse(raw)
        if isinstance(body.get('results'),dict):
            ref=body['results']
            if ref.get('ticker')!=capture['ticker'] or {k:ref.get(k) for k in capture['identity']}!=capture['identity']:
                raise ValueError('raw reference mismatch')
            reference_seen=True
        if isinstance(body.get('results'),list):
            if body.get('ticker')!=capture['ticker'] or body.get('adjusted') is not adjusted or body.get('status') not in ('OK','DELAYED'):
                raise ValueError('raw basis/status mismatch')
            for row in body['results']:
                n=normalize(row,capture['ticker'],day)
                n['adjustment']=capture['adjustment']
                if n['t'] in reconstructed and reconstructed[n['t']]!=n: raise ValueError('raw conflict')
                reconstructed[n['t']]=n
    if not reference_seen: raise ValueError('raw reference absent')
    if [reconstructed[t] for t in sorted(reconstructed)]!=capture['rows']:
        raise ValueError('normalized capture not bound to raw rows')
    seen=set()
    for row in capture['rows']:
        expected=normalize(row,capture['ticker'],day)
        expected['adjustment']=capture['adjustment']
        if row.get('ticker')!=capture['ticker'] or expected!=row:
            raise ValueError('normalized row changed')
        if not capture['start_t']<=row['t']<=capture['end_t'] or row['t'] in seen:
            raise ValueError('capture range or duplicate')
        seen.add(row['t'])
    return permit


def publish(root, archive, manifest_path, capture, expected_head, *, corrections=False):
    """CAS under existing writer; recoverable two-file publication, fail-closed reader."""
    with writer(root):
        permit=verify_capture(root,capture)
        if corrections and not permit.get('correction_ref'): raise ValueError('correction permit required')
        pending=root/'archive-pending.json'
        if pending.exists(): raise ValueError('pending transaction requires recover() first')
        original=archive.read_bytes()
        if digest(original)!=expected_head: raise ValueError('archive expected-head mismatch')
        manifest_raw=manifest_path.read_bytes();manifest=json.loads(manifest_raw)
        entry=manifest['files'][capture['ticker']]
        if entry['sha256']!=expected_head or (Path(manifest['root'])/entry['path']).resolve()!=archive.resolve():
            raise ValueError('manifest binding mismatch')
        data,counts=reconcile(original,capture,corrections=corrections)
        if data==original: return dict(counts,sha256=expected_head,outcome='unchanged')
        new_sha=digest(data)
        immutable(root/'archive-backups'/(expected_head+'.jsonl'),original)
        immutable(root/'archive-backups'/(digest(manifest_raw)+'.manifest.json'),manifest_raw)
        immutable(root/'archive-generations'/(new_sha+'.jsonl'),data)
        entry.update(sha256=new_sha,bytes=len(data),qualification='mixed_archive_legacy_unqualified_scoped_new_evidence',
                     previous_archive_sha256=expected_head)
        manifest['bytes']=sum(e['bytes'] for e in manifest['files'].values())
        record={'schema':SCHEMA,'archive':str(archive.resolve()),'manifest':str(manifest_path.resolve()),
                'before':expected_head,'after':new_sha,'manifest_before':digest(manifest_raw),'new_manifest':manifest,
                'counts':counts,'capture_sha256':digest(encode(capture))}
        atomic(pending,encode(record))
        if digest(archive.read_bytes())!=expected_head or digest(manifest_path.read_bytes())!=digest(manifest_raw):
            raise ValueError('source changed before publication')
        atomic(archive,data)
        atomic(manifest_path,encode(manifest))
        if digest(archive.read_bytes())!=new_sha: raise ValueError('readback failed')
        immutable(root/'archive-receipts'/(digest(encode(record))+'.json'),encode(record))
        pending.unlink()
        return dict(counts,sha256=new_sha,outcome='appended')


def recover(root):
    with writer(root):
        pending=root/'archive-pending.json';record=json.loads(pending.read_bytes())
        archive=Path(record['archive']);manifest=Path(record['manifest'])
        current=digest(archive.read_bytes());mr=manifest.read_bytes()
        if current not in (record['before'],record['after']): raise ValueError('unowned archive conflict')
        if digest(mr) not in (record['manifest_before'],digest(encode(record['new_manifest']))):
            raise ValueError('unowned manifest conflict')
        data=(root/'archive-generations'/(record['after']+'.jsonl')).read_bytes()
        if digest(data)!=record['after']: raise ValueError('generation corrupted')
        atomic(archive,data);atomic(manifest,encode(record['new_manifest']))
        immutable(root/'archive-receipts'/(digest(encode(record))+'.json'),encode(record))
        pending.unlink()
        return record
