"""Synchronous owner-only update-before-read; no scheduler or vendor client in readers."""
from pathlib import Path
from .maintain import digest, encode, atomic, immutable, read, writer, now
from .archive_refresh import fetch_exact, publish


def update_before_read(root, client, permit, archive, manifest, expected_head, *, read_id):
    """A new consumer read MUST use a new read_id. Same-ID retries are acknowledgment replay.

    Owner supplies explicit admitted interval, basis and pinned retained inventory.
    No cached-age skip; no consumer acquisition authority; no cross-ID coalescing.
    """
    if not isinstance(read_id,str) or not read_id.strip() or len(read_id)>200:
        raise ValueError('bounded nonempty read_id required')
    root=Path(root);archive=Path(archive);manifest=Path(manifest)
    request=dict(read_id=read_id,permit_sha256=digest(encode(permit)),archive=str(archive.resolve()),
                 expected_head=expected_head,interface='fetch.update-before-read@1')
    slot=root/'receipts'/('update-before-read-'+digest(read_id.encode())+'.json')
    previous=read(slot)
    if previous:
        if previous['request']!=request: raise ValueError('read_id reused with incompatible scope')
        return dict(previous,acknowledgment_replay=True)
    receipt=dict(request=request,owner='B02/fetch.massive',started_at=now(),status='pending',
                 purpose='owner source check before consumer read',canonical_current=False,
                 historical_fallback='explicit only; original snapshot remains historical on failure')
    calls_before=client.calls
    try:
        with writer(root):
            # Exclusive creation prevents two same-ID invocations from duplicating acquisition.
            if slot.exists():
                previous=read(slot)
                if previous['request']!=request: raise ValueError('read_id reused with incompatible scope')
                return dict(previous,acknowledgment_replay=True)
            immutable(slot,encode(receipt))
            capture=fetch_exact(client,permit)
        result=publish(root,archive,manifest,capture,expected_head)
        raw=archive.read_bytes()
        if digest(raw)!=result['sha256']: raise ValueError('consumer readback changed')
        receipt.update(status='source_checked_local_readback',finished_at=now(),
                       source_calls=client.calls-calls_before,source_status=capture['source_status'],
                       requested_start=permit['start_t'],requested_end=permit['end_t'],
                       requested_cutoff=permit['cutoff'],source_last_returned=max((r['t'] for r in capture['rows']),default=None),
                       adjustment=capture['adjustment'],missing_minutes=capture['missing_minutes'],
                       gap_meaning=capture['gap_meaning'],capture_sha256=digest(encode(capture)),
                       destination=str(archive),bytes=len(raw),sha256=result['sha256'],result=result,
                       consumer_read='owner readback only; independent reader acknowledgment pending')
    except Exception as exc:
        receipt.update(status='failed',finished_at=now(),source_calls=client.calls-calls_before,
                       error_type=type(exc).__name__,reason='owner check/application failed; inspect existing raw/quarantine/retry/pending evidence',
                       consumer_read='no current-read permission; explicit historical-only fallback')
        if slot.exists() and read(slot).get('request')==request: atomic(slot,encode(receipt))
        raise
    atomic(slot,encode(receipt))
    return receipt
