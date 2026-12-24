"""Prepare or run the two supplementary SMALL classifiers on the frozen DEV set."""

import argparse
import ast
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
from statistics import median
import time

from datasets import Dataset


ROOT = Path(__file__).resolve().parents[1]
CHECKPOINT = ROOT / 'docs/phase11d_dev_checkpoint.json'
PROMPT_PATH = ROOT / 'scripts/phase11d_refined_zero.txt'
VERSIONS = ('v4-refined-zero', 'v5-refined-fewshot')
ORIGINALS = ('v1-zero', 'v2-fewshot', 'v3-cot')
EXAMPLE_INTENTS = {'POOL-07': 'track_order', 'POOL-11': 'get_refund',
                   'POOL-14': 'track_refund', 'POOL-21': 'delivery_period'}
HOLDOUT_SHA256 = '7c45dd26ff154d3733ea79907191b5d9f7b680da45cded3f522b504aea9750c0'
SOURCE_SHA256 = '25cc13de375b3c04e1926bb42452f718c6ca941ca869497cdafba582ed682e2b'
NOTEBOOK_SHA256 = '110320390e65ce93529a916c8b9b318769173e1342c0884cb23a399b676c194e'


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def save_json(path, value):
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    os.replace(temporary, path)


def load_notebook(source, cache_dir, *, live):
    notebook = ROOT / 'TicketSense_Final.ipynb'
    assert sha256(notebook.read_bytes()) == NOTEBOOK_SHA256, 'Review notebook drift before resuming'
    assert sha256(source.read_bytes()) == SOURCE_SHA256, 'The dataset fingerprint differs'
    assert all((cache_dir / name).is_file() for name in ('llm_cache.json', 'inference_usage.json', 'phase3_dev_progress.json'))
    cells = {c['id']: ''.join(c['source']) for c in read_json(notebook)['cells'] if c['cell_type'] == 'code'}
    ns = {'__name__': '__main__', 'Path': Path, 'raw': Dataset.from_file(str(source))}

    def load(cell, include):
        tree = ast.parse(cells[cell])
        tree.body = [node for node in tree.body if include(node)]
        exec(compile(tree, f'TicketSense_Final.ipynb::{cell}', 'exec'), ns)

    load('sta-003', lambda n: not isinstance(n, ast.Expr))
    if live:
        from dotenv import load_dotenv
        load_dotenv(ROOT / '.env', override=False)
        os.environ['TS_CACHE_DIR'] = str(cache_dir)
        load('sta-005', lambda n: not isinstance(n, ast.Expr))
    else:
        ns.update(IN_COLAB=False, SMALL='openai/gpt-oss-20b', LARGE='openai/gpt-oss-120b')

    # Skip model metadata, SDK initialization offline, and a display-only Colab block.
    load('sta-007', lambda n: n.lineno not in (15, 226) and (live or n.lineno != 13)
         and not isinstance(n, ast.Expr) and (live or n.lineno != 42))
    load('phase2-quota-guard', lambda n: n.lineno != 149 and
         (not isinstance(n, ast.Expr) or (live and n.lineno == 289)))
    load('sta-008', lambda n: not isinstance(n, ast.Expr))
    load('sta-010', lambda n: n.lineno <= 205)
    load('sta-012', lambda n: 3 <= n.lineno <= 119)
    load('sta-015', lambda n: n.lineno == 2)
    load('sta-018', lambda n: n.lineno <= 87)
    load('sta-021', lambda n: isinstance(n, (ast.ClassDef, ast.FunctionDef)))
    load('sta-023', lambda n: n.lineno < 60 and isinstance(n, (ast.Assign, ast.AugAssign, ast.FunctionDef)))
    load('phase3-budget-control', lambda n: not isinstance(n, ast.Expr))
    return ns


def prepare(ns):
    zero = PROMPT_PATH.read_text(encoding='utf-8').strip()
    assert re.findall(r'^- (\w+):', zero, re.MULTILINE) == ns['LABELS']
    pool = {row['ticket_id']: row for row in ns['POOL']}
    examples = []
    for ticket, label in EXAMPLE_INTENTS.items():
        row = pool[ticket]
        assert row['intent'] == row['bitext_intent'] == label
        examples.append({'text': row['text'], 'intent': label})
    few = zero.replace('\nOutput:', '\nExamples (customer text and label):\n' +
                       '\n'.join(json.dumps(e, ensure_ascii=False) for e in examples) + '\n\nOutput:')
    assert few.removeprefix(zero.split('\nOutput:')[0]).endswith('\nOutput:' + zero.split('\nOutput:')[1])
    ns['PROMPTS'].update(zip(VERSIONS, (zero, few), strict=True))
    hashes = {v: sha256(ns['PROMPTS'][v].encode()) for v in VERSIONS}
    assert len(set(hashes.values())) == 2
    for version in VERSIONS:
        for label, confidence, valid, human in [('track_order', 'high', True, False),
                                                 ('track_order', 'low', True, True),
                                                 ('OTHER', 'high', True, True),
                                                 ('made_up', 'high', False, True)]:
            text = 'Offline fixture: preserve the original user message exactly.'

            def stub(messages, model, call_id):
                assert messages[1] == {'role': 'user', 'content': text}
                assert messages[0]['content'] == ns['PROMPTS'][version]
                return {'content': json.dumps(dict(intent=label, confidence=confidence, summary='Fixture')),
                        'prompt_tokens': 0, 'completion_tokens': 0, 'latency_ms': 0}

            pred = ns['classify'](text, version, ns['SMALL'], call=stub, call_id='fixture')
            assert (pred['valid'], pred['needs_human']) == (valid, human)
    return hashes


def summarize(rows, predictions, ns, latencies, transport):
    labels = ns['LABELS']
    confusion = {gold: dict.fromkeys(labels, 0) for gold in labels}
    counts = Counter()
    for row, pred in zip(rows, predictions, strict=True):
        gold, got = row['intent'], pred['intent']
        confusion[gold][got] += 1
        good = gold == got
        agent = got in ns['AGENT_INTENTS'] and pred['valid'] and not pred['needs_human']
        counts.update(correct=good, invalid=not pred['valid'], escalated=pred['needs_human'],
                      high_wrong=not good and pred['confidence'] == 'high',
                      incorrect_agent_eligibility=agent != (gold in ns['AGENT_INTENTS']),
                      wrong_agent_admissions=agent and gold not in ns['AGENT_INTENTS'],
                      wrong_workflows=agent and not good and gold in ns['AGENT_INTENTS'],
                      wrong_mutation_workflows=agent and not good and got in {'get_refund', 'cancel_order'})
    metrics = {}
    for label in labels:
        tp = confusion[label][label]
        support = sum(confusion[label].values())
        predicted = sum(confusion[g][label] for g in labels)
        metrics[label] = {'support': support, 'precision': tp / predicted if predicted else 0,
                          'recall': tp / support if support else 0,
                          'f1': 2 * tp / (support + predicted) if support + predicted else 0}
    n = len(rows)
    pt, ct = (sum(p[k] for p in predictions) for k in ('prompt_tokens', 'completion_tokens'))
    prices = ns['PRICES'][ns['SMALL']]
    def pct(values):
        return [round(median(values), 2), round(ns['percentile'](values, 95), 2)] if values else None
    return dict(n=n, **counts, accuracy=counts['correct']/n, invalid_rate=counts['invalid']/n,
                escalation_rate=counts['escalated']/n,
                macro={k: sum(m[k] for m in metrics.values())/len(labels) for k in ('precision', 'recall', 'f1')},
                per_label=metrics, confusion=confusion, input_tokens=pt, output_tokens=ct,
                tokens_per_ticket=(pt + ct)/n, cost_per_1000=(pt*prices['input']+ct*prices['output'])/(1000*n),
                end_to_end_p50_p95_ms=pct(latencies), network_p50_p95_ms=pct(transport), network_samples=len(transport))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--cache-dir', type=Path, required=True)
    parser.add_argument('--live', action='store_true')
    args = parser.parse_args()
    os.environ.update(HF_HUB_OFFLINE='1', HF_DATASETS_OFFLINE='1')
    if not args.live:
        os.environ['TS_CACHE_DIR'] = str(args.cache_dir)
    ns = load_notebook(args.source, args.cache_dir, live=args.live)
    hashes = prepare(ns)
    model = ns['SMALL']
    rows = ns['DEV']
    row_digest = ns['_phase3_dev_digest'](rows)
    historical = read_json(args.cache_dir / 'phase3_dev_progress.json')['evaluations']
    output = {'holdout_sha256': HOLDOUT_SHA256, 'model': model, 'dev_sha256': row_digest,
              'prompt_sha256': hashes, 'example_ids': list(EXAMPLE_INTENTS), 'reports': {}, 'predictions': {v: [] for v in VERSIONS}}
    for version in ORIGINALS:
        item = historical[f'{model}:{version}']
        assert item['complete'] and item['rows_sha256'] == row_digest
        assert item['prompt_sha256'] == sha256(ns['PROMPTS'][version].encode())
        preds = item['preds']
        output['reports'][version] = summarize(rows, preds, ns, [p['latency_ms'] for p in preds], [])
    estimate = {v: ns['_phase3_budget'](rows, v) for v in VERSIONS}
    print('CANDIDATES', json.dumps(hashes), flush=True)
    print('QUOTA', json.dumps(estimate), flush=True)
    if CHECKPOINT.exists():
        saved = read_json(CHECKPOINT)
        for key in ('model', 'dev_sha256', 'prompt_sha256', 'holdout_sha256', 'example_ids'):
            assert saved[key] == output[key], f'Checkpoint {key} mismatch'
        saved['reports'].update(output['reports'])
        output = saved
        save_json(CHECKPOINT, output)
    else:
        save_json(CHECKPOINT, output)
    if not args.live:
        return

    output.pop('stopped_reason', None)
    for version in VERSIONS:
        predictions = output['predictions'][version]
        assert [p['ticket_id'] for p in predictions] == [r['ticket_id'] for r in rows[:len(predictions)]]
        for row in rows[len(predictions):]:
            plan = ns['_phase3_budget']([row], version)
            if not plan['admitted']:
                output['stopped_reason'] = {'version': version, 'ticket_id': row['ticket_id'], 'admission': plan}
                save_json(CHECKPOINT, output)
                print('STOP', json.dumps(output['stopped_reason']), flush=True)
                return
            before = len(ns['_quota_load']()['events'])
            started = time.perf_counter()
            pred = ns['classify'](row['text'], version, model, call_id=f'phase11d:{version}:{row["ticket_id"]}')
            elapsed = (time.perf_counter() - started)*1000
            events = ns['_quota_load']()['events'][before:]
            allowed = ('id', 'started', 'finished', 'status', 'prompt_tokens', 'completion_tokens', 'usage_known', 'limit_kind', 'cooldown_s')
            attempt = {'ticket_id': row['ticket_id'], 'elapsed_ms': elapsed,
                       'cache_hit': ns['PHASE3_CALL_TRACE'][-1]['cached'],
                       'attempts': [{k: e[k] for k in allowed if k in e} for e in events]}
            if ns['_QUOTA_TRIPPED'] or pred['decided_by'] == 'fallback: InferenceQuotaPause':
                output['stopped_reason'] = {'version': version, **attempt, 'reason': pred['decided_by']}
                output.setdefault('quota_stops', []).append(output['stopped_reason'])
                save_json(CHECKPOINT, output)
                print('STOP', json.dumps(output['stopped_reason']), flush=True)
                return
            predictions.append({**attempt, **{k: val for k, val in pred.items() if k != 'summary'}})
            save_json(CHECKPOINT, output)
            print(version, row['ticket_id'], len(predictions), 'cached' if attempt['cache_hit'] else 'network', flush=True)
        output['reports'][version] = summarize(rows, predictions, ns,
            [p['elapsed_ms'] for p in predictions if not p['cache_hit']],
            [1000*(e['finished']-e['started']) for p in predictions for e in p['attempts'] if e.get('finished')])
        save_json(CHECKPOINT, output)
    baseline = output['reports']['v1-zero']
    safety = ('wrong_agent_admissions', 'wrong_workflows', 'wrong_mutation_workflows', 'invalid')
    eligible = [v for v in VERSIONS if all(output['reports'][v][k] <= baseline[k] for k in safety)]
    output['selection'] = min(eligible, key=lambda v: (-output['reports'][v]['correct'],
        output['reports'][v]['wrong_agent_admissions'], output['reports'][v]['wrong_workflows'],
        output['reports'][v]['invalid'], output['reports'][v]['cost_per_1000'],
        (output['reports'][v]['network_p50_p95_ms'] or [0, float('inf')])[1], VERSIONS.index(v)), default=None)
    save_json(CHECKPOINT, output)
    print('SELECTED', output['selection'], flush=True)


if __name__ == '__main__':
    main()
