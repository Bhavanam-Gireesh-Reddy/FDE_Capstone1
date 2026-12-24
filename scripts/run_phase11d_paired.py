"""Verify frozen evidence, then optionally execute one admitted SMALL baseline batch."""

import argparse
import inspect
import os
from pathlib import Path
import time

import numpy as np

import run_phase11d_grouped_independent as frozen
from run_phase11_api_validation import fmt_ist, quota_snapshot
from run_phase11d_dev import HOLDOUT_SHA256, load_notebook, read_json, save_json, sha256
from run_phase11d_hybrid_offline import digest, holdout_manifest, prior_exclusions
from run_phase11d_independent import code_hashes, frozen_agreement, path_sha


OUT = frozen.DOCS / 'phase11d_paired_checkpoint.json'
VERSION = 'v1-zero'
MODEL = 'openai/gpt-oss-20b'


def verify(ns, cache_dir):
    manifest = read_json(frozen.MANIFEST)
    svm = read_json(frozen.RESULT)
    prior = read_json(frozen.groups.CHECKPOINT)
    assert manifest.pop('identity_sha256') == digest(manifest)
    assert svm['manifest_sha256'] == path_sha(frozen.MANIFEST)
    assert manifest['model_sha256'] == path_sha(frozen.MODEL)
    assert manifest['code_sha256'] == code_hashes()
    assert manifest['evaluation_script_sha256'] == path_sha(Path(frozen.__file__))
    assert manifest['grouping_sha256'] == path_sha(Path(frozen.groups.__file__))
    assert manifest['historical_checkpoint_sha256'] == path_sha(frozen.groups.CHECKPOINT)
    with np.load(frozen.MODEL, allow_pickle=False) as stored:
        assert digest(stored['terms'].tolist()) == manifest['vocabulary_sha256']
        assert stored['labels'].tolist() == ns['LABELS'] == manifest['labels']
        for name in ('idf', 'weights', 'intercept'):
            assert sha256(stored[name].tobytes()) == manifest[name + '_sha256']
    policy = manifest['hybrid']
    assert policy['rule_sha256'] == sha256(inspect.getsource(frozen_agreement).encode())
    assert MODEL == ns['SMALL'] == policy['llm_model']
    assert policy['llm_prompt_sha256'] == sha256(ns['PROMPTS'][VERSION].encode())
    hashes = frozen.evidence(cache_dir)
    mutable = {'llm_cache.json', 'inference_usage.json'}
    for name, value in prior['protected_sha256'].items():
        if name not in mutable or not OUT.exists():
            assert hashes[name] == value, name
    rows = holdout_manifest(ns, *prior_exclusions(ns))
    assert digest(rows) == HOLDOUT_SHA256 == svm['holdout_sha256'] == manifest['holdout_sha256']
    keys = [ns['_phase3_cache_key'](row, VERSION) for row in rows]
    assert len(set(keys)) == 120 and digest(keys) == svm['baseline_plan']['ordered_key_digest']
    predictions = []
    for row, rec in zip(rows, svm['predictions'], strict=True):
        assert row['ticket_id'] == rec['ticket_id'] and rec['text_sha256'] == sha256(row['text'].encode())
        assert rec['gold'] == row['intent'] == rec['prediction']
        predictions.append(dict(intent=rec['prediction'], valid=rec['valid'], confidence=rec['confidence'],
                                needs_human=rec['needs_human'], prompt_tokens=0, completion_tokens=0))
    assert digest(predictions) == svm['predictions_sha256'] and svm['metrics']['correct'] == 120
    hashes.update({p.name: path_sha(p) for p in (frozen.MANIFEST, frozen.RESULT, frozen.MODEL,
                                                  frozen.groups.CHECKPOINT)})
    return rows, keys, {k: v for k, v in hashes.items() if k not in mutable}


def snapshot(ns):
    now = time.time()
    state = ns['_quota_load']()
    info = state['models'][MODEL]
    events = [e for e in state['events'] if e['model'] == MODEL]
    recent = [e for e in events if now-e['started'] < 60.1]
    assert not any(e['status'] == 'pending' for e in events)
    assert ns['CACHE'] == read_json(Path(ns['CACHE_PATH']))
    return dict(as_of=fmt_ist(now), rolling=quota_snapshot(ns['_QUOTA_LEDGER_PATH'], now)[MODEL],
                cache=len(ns['CACHE']), ledger_events=len(state['events']), minute_requests=len(recent),
                minute_reservations=sum(e['reserved_tokens'] for e in recent),
                headers=info.get('headers', {}), observed=fmt_ist(info['observed_at']),
                policy=ns['PACING_POLICY'], events_sha256=digest(state['events']), cache_sha256=digest(ns['CACHE']))


def plan(ns, rows):
    state = ns['_quota_load']()
    now = time.time()
    active = sorted(max(e['started'], e.get('finished') or 0) for e in state['events']
                    if e['model'] == MODEL and max(e['started'], e.get('finished') or 0) >= now-86400)
    size = min(60, len(rows))
    budget = ns['_phase3_budget'](rows[:size], VERSION)
    needed = budget['uncached_requests'] + budget['retry_reserve']
    releases = max(0, len(active) + needed - 90)
    info = state['models'][MODEL]
    earliest = max(now, info.get('blocked_until', 0), active[releases-1]+86401 if releases else now)
    remaining = budget['provider_unexpired_remaining']
    if remaining is not None and remaining < needed + 10:
        earliest = max(earliest, info['request_reset_at']+1)
    result = {'requested': budget, 'request_window_ist': fmt_ist(earliest), 'admitted_size': 0}
    for count in range(size, 0, -1):
        test = ns['_phase3_budget'](rows[:count], VERSION)
        if test['admitted'] and test['uncached_requests'] + test['retry_reserve'] <= 90-len(active):
            result.update(admitted_size=count, admitted=test)
            break
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--cache-dir', type=Path, required=True)
    parser.add_argument('--live', action='store_true')
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError('Assertions required')
    os.environ.update(TS_CACHE_DIR=str(args.cache_dir), HF_HUB_OFFLINE='1', HF_DATASETS_OFFLINE='1')
    ns = load_notebook(args.source, args.cache_dir, live=args.live)
    rows, keys, hashes = verify(ns, args.cache_dir)
    checkpoint = read_json(OUT) if OUT.exists() else dict(protected=hashes, holdout_sha256=HOLDOUT_SHA256,
        ordered_keys_sha256=digest(keys), prompt=VERSION, model=MODEL, predictions=[], batches=[])
    assert checkpoint['protected'] == hashes and checkpoint['ordered_keys_sha256'] == digest(keys)
    done = checkpoint['predictions']
    for i, pred in enumerate(done):
        assert pred['ticket_id'] == rows[i]['ticket_id'] and keys[i] in ns['CACHE']
        assert digest(ns['CACHE'][keys[i]]) == pred['cache_digest']
    if len(done) == len(rows):
        return
    start = len(done)
    before = snapshot(ns)
    admission = plan(ns, rows[start:])
    print(before, admission, flush=True)
    if not args.live:
        return
    batch = dict(before=before, start=start, admission=admission)
    checkpoint['batches'].append(batch)
    checkpoint['status'] = 'running' if admission['admitted_size'] else 'quota_blocked'
    save_json(OUT, checkpoint)
    end = start + admission['admitted_size']
    initial_cache = ns['CACHE'].copy()
    initial_events = ns['_quota_load']()['events']
    for i in range(start, end):
        step = ns['_phase3_budget'](rows[i:end], VERSION)
        if not step['admitted']:
            batch['stop'] = step
            checkpoint['status'] = 'quota_blocked'
            break
        offset = len(ns['_quota_load']()['events'])
        t0 = time.perf_counter()
        pred = ns['classify'](rows[i]['text'], VERSION, MODEL, call_id='paired:'+rows[i]['ticket_id'])
        elapsed = (time.perf_counter()-t0)*1000
        events = ns['_quota_load']()['events'][offset:]
        assert all(e['model'] == MODEL for e in events)
        if ns['_QUOTA_TRIPPED'] or keys[i] not in ns['CACHE']:
            checkpoint['status'] = 'quota_blocked' if ns['_QUOTA_TRIPPED'] or 'QuotaPause' in pred['decided_by'] else 'transport_failure'
            batch['stop'] = dict(ticket_id=rows[i]['ticket_id'], reason=pred['decided_by'], events=events)
            break
        done.append(dict(ticket_id=rows[i]['ticket_id'], cache_digest=digest(ns['CACHE'][keys[i]]),
                         elapsed_ms=elapsed, events=events, cached=ns['PHASE3_CALL_TRACE'][-1]['cached'],
                         **{k: v for k, v in pred.items() if k != 'summary'}))
        save_json(OUT, checkpoint)
        print('Saved', rows[i]['ticket_id'], flush=True)
    if checkpoint['status'] == 'running':
        checkpoint['status'] = 'complete' if len(done) == 120 else 'batch_complete'
    batch['after'] = snapshot(ns)
    batch['completed'] = len(done) - start
    assert ns['_quota_load']()['events'][:len(initial_events)] == initial_events
    assert all(ns['CACHE'][k] == value for k, value in initial_cache.items())
    assert verify(ns, args.cache_dir)[2] == hashes
    batch['prefixes_and_protected_evidence_verified'] = True
    checkpoint['next'] = plan(ns, rows[len(done):]) if len(done) < 120 else None
    save_json(OUT, checkpoint)
    print(checkpoint['status'], len(done), checkpoint['next'], flush=True)


if __name__ == '__main__':
    main()
