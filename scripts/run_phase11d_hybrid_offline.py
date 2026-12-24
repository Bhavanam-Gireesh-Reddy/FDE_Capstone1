"""Fit local text baselines and replay cached DEV classifications without a client."""

import argparse
from collections import Counter, defaultdict
import json
import os
from pathlib import Path
import random
import re
import time
import unicodedata

import numpy as np

from run_phase11d_dev import HOLDOUT_SHA256, load_notebook, read_json, save_json, sha256, summarize


ROOT = Path(__file__).resolve().parents[1]
SEED = 'ticketsense-phase11d-hybrid-v1'
HOLDOUT_SEED = 'ticketsense-phase11d-holdout-v1'
TRIGRAM_THRESHOLD = 0.82
WORD = re.compile(r'[^\W_]+', re.UNICODE)


def digest(value):
    return sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode())


def rank(seed, purpose, key):
    return sha256(f'{seed}|{purpose}|{key}'.encode())


def skeleton(text):
    text = unicodedata.normalize('NFKC', text).casefold()
    text = re.sub(r'(?<!\w)(?:krt|inv)-[0-9]+\b', ' ticketnumber ', text)
    text = re.sub(r'\d+(?:[.,]\d+)*', ' number ', text)
    return ' '.join(WORD.findall(text))


def stratum(row, in_scope):
    intent = row['intent']
    return intent if intent in in_scope else 'OTHER/' + intent


def prior_exclusions(ns):
    names = ('DEV', 'TEST', 'POOL')
    provenance = ns['SPLIT_PROVENANCE']
    source_ids = {row['row_id'] for name in names for row in provenance[name]}
    texts = [row[key] for name in ('SAMPLE', 'AGENT_SET') for row in ns[name] for key in ('raw', 'text')]
    texts.extend(row['text'] for name in names for row in ns[name])
    texts.extend(row['normalized_raw'] for name in names for row in provenance[name])
    shipped = next(i for i in ns['ORDER_IDS'] if ns['ORDERS'][i]['status'] == 'shipped')
    texts.append(f'Where is my order {shipped}? Please track it.')
    return source_ids, texts


def holdout_manifest(ns, protected_ids, protected_texts):
    """Reconstruct the ordered manifest and verify its sealed fingerprint."""
    norm = ns['norm']
    exact = {norm(text) for text in protected_texts}
    templates = {skeleton(text) for text in protected_texts}
    seen_raw = set()
    groups = defaultdict(list)
    for row in ns['ALL_ROWS']:
        raw = row['instruction']
        key = norm(raw)
        if row['row_id'] in protected_ids or key in exact or key in seen_raw or skeleton(raw) in templates:
            continue
        seen_raw.add(key)
        groups[stratum(row, ns['IN_SCOPE'])].append(row)
    other = sorted((s for s in groups if s.startswith('OTHER/')), key=lambda s: rank(HOLDOUT_SEED, 'other', s))
    assert len(other) == 15
    targets = dict.fromkeys(ns['IN_SCOPE'], 8)
    targets.update({name: 1 + (i < 9) for i, name in enumerate(other)})
    manifest = []
    for category, target in targets.items():
        selected = 0
        for row in sorted(groups[category], key=lambda r: rank(HOLDOUT_SEED, 'source', r['row_id'])):
            rid, raw = row['row_id'], row['instruction']
            text = ns['fill_placeholders'](raw, None, random.Random(int(rank(HOLDOUT_SEED, 'render', rid), 16)))
            keys = {norm(raw), norm(text)}
            forms = {skeleton(raw), skeleton(text)}
            if keys & exact or forms & templates or '{{' in text or '}}' in text:
                continue
            exact.update(keys)
            templates.update(forms)
            manifest.append(dict(row_id=rid, normalized_raw=norm(raw), text=text,
                                 intent=ns['to_label'](row['intent']), bitext_intent=row['intent']))
            selected += 1
            if selected == target:
                break
        assert selected == target
    manifest.sort(key=lambda row: rank(HOLDOUT_SEED, 'order', row['row_id']))
    ordered = [dict(ticket_id=f'REV-{i:03d}', **row) for i, row in enumerate(manifest, 1)]
    assert len(ordered) == 120 and digest(ordered) == HOLDOUT_SHA256
    return ordered


def holdout_exclusions(ns, protected_ids, protected_texts):
    ordered = holdout_manifest(ns, protected_ids, protected_texts)
    return {r['row_id'] for r in ordered}, [r[k] for r in ordered for k in ('normalized_raw', 'text')]


def trigrams(text):
    padded = f'  {text}  '
    return {padded[i:i+3] for i in range(len(padded)-2)}


class TemplateIndex:
    def __init__(self):
        self.exact = set()
        self.postings = defaultdict(list)
        self.sizes = []

    def add(self, form):
        if form in self.exact:
            return
        self.exact.add(form)
        grams = trigrams(form)
        position = len(self.sizes)
        self.sizes.append(len(grams))
        for gram in grams:
            self.postings[gram].append(position)

    def match(self, form):
        if form in self.exact:
            return True
        grams = trigrams(form)
        possible = Counter(position for gram in grams for position in self.postings.get(gram, ()))
        return any(common >= TRIGRAM_THRESHOLD * (len(grams) + self.sizes[i] - common)
                   for i, common in possible.items())


def make_split(ns):
    protected_ids, protected_texts = prior_exclusions(ns)
    sealed_ids, sealed_texts = holdout_exclusions(ns, protected_ids, protected_texts)
    protected_ids |= sealed_ids
    protected_texts.extend(sealed_texts)
    normalize = ns['norm']
    exact = {normalize(t) for t in protected_texts}
    index = TemplateIndex()
    for t in protected_texts:
        index.add(skeleton(t))
    pools = defaultdict(list)
    for row in ns['ALL_ROWS']:
        if row['row_id'] not in protected_ids:
            pools[stratum(row, ns['IN_SCOPE'])].append(row)
    result = {}
    exclusions = Counter()
    for split in ('validation', 'train'):
        records = []
        for name, rows in sorted(pools.items()):
            other = name.startswith('OTHER/')
            count = (6 if other else 30) if split == 'validation' else (20 if other else 100)
            selected = 0
            for row in sorted(rows, key=lambda r: rank(SEED, split, r['row_id'])):
                rid, raw = row['row_id'], row['instruction']
                rng = random.Random(int(rank(SEED, 'render', rid), 16))
                text = ns['fill_placeholders'](raw, None, rng)
                keys = {normalize(raw), normalize(text)}
                forms = {skeleton(raw), skeleton(text)}
                if keys & exact or '{{' in text or '}}' in text:
                    exclusions['exact_or_unresolved'] += 1
                    continue
                if any(index.match(form) for form in forms):
                    exclusions['template_neighbor'] += 1
                    continue
                exact.update(keys)
                for form in forms:
                    index.add(form)
                records.append(dict(row_id=rid, intent=ns['to_label'](row['intent']), text=text, raw=raw))
                selected += 1
                if selected == count:
                    break
            assert selected == count, (split, name, selected)
        result[split] = records
    assert len(result['validation']) == 450 and len(result['train']) == 1500
    assert not ({r['row_id'] for r in result['train']} & {r['row_id'] for r in result['validation']})
    return result, dict(exclusions)


def features(text):
    words = skeleton(text).split()
    chars = '^' + ' '.join(words) + '$'
    return Counter([*(f'w:{w}' for w in words),
                    *(f'b:{a} {b}' for a, b in zip(words, words[1:])),
                    *(f'c:{chars[i:i+n]}' for n in (3, 4) for i in range(len(chars)-n+1))])


class Tfidf:
    def __init__(self, texts):
        document_frequency = Counter(f for text in texts for f in features(text))
        # Each feature contributes once per document because Counter iteration yields its keys.
        terms = sorted(document_frequency, key=lambda f: (-document_frequency[f], f))
        terms = [term for term in terms if document_frequency[term] >= 2][:4096]
        self.indices = {term: i for i, term in enumerate(terms)}
        self.idf = np.array([1 + np.log((1 + len(texts))/(1 + document_frequency[t])) for t in terms], dtype=np.float32)

    def vector(self, text):
        x = np.zeros(len(self.indices), dtype=np.float32)
        for term, count in features(text).items():
            index = self.indices.get(term)
            if index is not None:
                x[index] = (1 + np.log(count)) * self.idf[index]
        length = np.linalg.norm(x)
        return x / length if length else x


def fit(x, y, objective):
    """Deterministic minibatch L2 softmax or one-vs-rest hinge optimization."""
    count = len(y)
    target = np.eye(13, dtype=np.float32)[y]
    weights = np.zeros((x.shape[1], 13), dtype=np.float32)
    intercept = np.zeros(13, dtype=np.float32)
    signs = 2*target - 1
    rng = np.random.default_rng(14511)
    for epoch in range(100):
        order = rng.permutation(count)
        rate = 1.0 / (1.0 + epoch/40)
        for start in range(0, count, 96):
            ids = order[start:start+96]
            batch = x[ids]
            scores = batch @ weights + intercept
            if objective == 'logistic':
                e = np.exp(scores - np.max(scores, axis=1, keepdims=True))
                gradient = e / e.sum(axis=1, keepdims=True) - target[ids]
            else:
                signed = signs[ids]
                gradient = np.where(scores*signed < 1, -signed, 0)
            weights -= rate * ((batch.T @ gradient)/len(ids) + 0.00025*weights)
            intercept -= rate * gradient.mean(axis=0)
    return weights, intercept


def semantic_rule(text, pred):
    """Use explicit context to reconcile only the two known intent boundaries."""
    revised = dict(pred)
    if not pred['valid'] or pred['confidence'] != 'high' or pred['needs_human']:
        return revised
    label = pred['intent']
    normalized = text.casefold()
    if label in {'get_refund', 'track_refund'}:
        active = re.search(r'\b(?:already (?:asked|applied|requested)|refund (?:was|has been) (?:approved|issued)|refund status)\b', normalized)
        new = re.search(r'\b(?:request a refund|apply for a refund|want (?:my money back|a refund))\b', normalized)
        if bool(active) != bool(new) and not re.search(r"\b(?:not|never|if)\b|n't", normalized):
            revised['intent'] = 'track_refund' if active else 'get_refund'
        else:
            revised.update(confidence='low', needs_human=True)
    if label in {'delivery_period', 'track_order'}:
        existing = re.search(r'\b(?:already (?:placed|ordered)|placed (?:my|an) order|shipped|krt-\d+)\b', normalized)
        general = re.search(r'\b(?:usually|typically|in general|if i order|before i order)\b', normalized)
        if bool(existing) != bool(general) and not re.search(r"\b(?:not|never)\b|n't", normalized):
            revised['intent'] = 'track_order' if existing else 'delivery_period'
        else:
            revised.update(confidence='low', needs_human=True)
    return revised


def agree(pred, local):
    if pred['valid'] and not pred['needs_human'] and pred['intent'] == local['intent']:
        return dict(pred)
    return dict(pred, confidence='low', needs_human=True)


def timed(fn, inputs):
    labels, times = [], []
    for pair in inputs:
        started = time.perf_counter_ns()
        labels.append(fn(*pair))
        times.append((time.perf_counter_ns()-started)/1e6)
    return labels, times


def report(ns, rows, preds, times):
    result = summarize(rows, preds, ns, times, [])
    result['agent_eligible'] = sum(p['intent'] in ns['AGENT_INTENTS'] and p['valid'] and not p['needs_human'] for p in preds)
    result['wrong_eligible_workflow'] = sum(p['intent'] in ns['AGENT_INTENTS'] and p['valid'] and not p['needs_human']
                                             and r['intent'] != p['intent'] for r, p in zip(rows, preds, strict=True))
    if times:
        result['local_p50_p95_ms'] = [round(float(np.median(times)), 6), round(ns['percentile'](times, 95), 6)]
        result['local_cpu_usd_per_1000_at_0.10_per_hour'] = sum(times)/len(times) * 0.10/3600
    return result


def main():
    options = argparse.ArgumentParser(description=__doc__)
    options.add_argument('--source', type=Path, required=True)
    options.add_argument('--cache-dir', type=Path, required=True)
    options.add_argument('--output', type=Path, required=True)
    args = options.parse_args()
    os.environ.update(TS_CACHE_DIR=str(args.cache_dir), HF_HUB_OFFLINE='1', HF_DATASETS_OFFLINE='1')
    ns = load_notebook(args.source, args.cache_dir, live=False)
    split, exclusions = make_split(ns)
    train, validation = split['train'], split['validation']
    dev = ns['DEV']
    vocabulary = Tfidf([r['text'] for r in train])
    x = np.stack([vocabulary.vector(r['text']) for r in train])
    y = np.array([ns['LABELS'].index(r['intent']) for r in train])
    output = {'seed': SEED, 'near_duplicate_jaccard': TRIGRAM_THRESHOLD, 'vocabulary_size': len(vocabulary.indices),
              'exclusions': exclusions, 'sealed_holdout_sha256': HOLDOUT_SHA256,
              'splits': {name: {'n': len(rows), 'labels': dict(Counter(r['intent'] for r in rows)), 'sha256': digest(rows)}
                         for name, rows in split.items()}, 'validation': {}, 'dev': {}, 'dev_predictions': {}, 'fit_seconds': {}}
    local = {}
    dev_timings = {}
    for objective in ('logistic', 'svm'):
        started = time.perf_counter()
        w, b = fit(x, y, objective)
        output['fit_seconds'][objective] = time.perf_counter()-started

        def predict(text):
            intent = ns['LABELS'][int(np.argmax(vocabulary.vector(text) @ w + b))]
            return dict(intent=intent, valid=True, confidence='high', needs_human=intent == 'OTHER',
                        prompt_tokens=0, completion_tokens=0)

        pred, times = timed(predict, ((r['text'],) for r in validation))
        output['validation'][objective] = report(ns, validation, pred, times)
        local[objective], dev_timings[objective] = timed(predict, ((r['text'],) for r in dev))
        output['dev'][objective] = report(ns, dev, local[objective], dev_timings[objective])
        output['dev_predictions'][objective] = [p['intent'] for p in local[objective]]

    historical = read_json(args.cache_dir / 'phase3_dev_progress.json')['evaluations']
    original = historical[f'{ns["SMALL"]}:v1-zero']
    revised = read_json(ROOT / 'docs/phase11d_dev_checkpoint.json')
    assert original['rows_sha256'] == revised['dev_sha256'] == ns['_phase3_dev_digest'](dev)
    v4 = revised['predictions']['v4-refined-zero']
    assert [r['ticket_id'] for r in v4] == [r['ticket_id'] for r in dev]
    cached = {'v1-zero': original['preds'], 'v4-refined-zero': v4}
    for version, preds in cached.items():
        output['dev'][version] = report(ns, dev, preds, [])
        historical_report = original['report'] if version == 'v1-zero' else revised['reports'][version]
        output['dev'][version]['historical_end_to_end_p50_p95_ms'] = (
            [historical_report['median_latency_ms'], historical_report['p95_latency_ms']]
            if version == 'v1-zero' else historical_report['end_to_end_p50_p95_ms'])
        output['dev_predictions'][version] = [p['intent'] for p in preds]
        semantic, times = timed(semantic_rule, ((r['text'], p) for r, p in zip(dev, preds, strict=True)))
        name = f'{version}+semantic'
        output['dev'][name] = report(ns, dev, semantic, times)
        output['dev_predictions'][name] = [(p['intent'], p['needs_human']) for p in semantic]
        for objective, local_preds in local.items():
            name = f'{version}+{objective}-agreement'
            agreement, times = timed(agree, zip(preds, local_preds, strict=True))
            combined = [rule + ml for rule, ml in zip(times, dev_timings[objective], strict=True)]
            output['dev'][name] = report(ns, dev, agreement, combined)
            output['dev_predictions'][name] = [(p['intent'], p['needs_human']) for p in agreement]

    current_few = ns['PROMPTS']['v2-fewshot']
    few = historical[f'{ns["SMALL"]}:v2-fewshot']
    cache = ns['CACHE']
    omitted = set(ns['FEWSHOT_TICKET_IDS'][-3:])
    without_other = ns['PROMPTS']['v1-zero'].replace('\nOutput:', '\nExamples (text // intent):\n' +
        '\n'.join(f'{r["text"]} // {r["intent"]}' for r in ns['_fewshot_rows'] if r['ticket_id'] not in omitted) + '\nOutput:')
    assert sha256(current_few.encode()) == few['prompt_sha256']
    assert sha256(without_other.encode()) == 'f73344a90fa9de9b5af570047c01aeec97207d55b5ce5e0c94630018c189a076'
    output['fewshot_integrity'] = {'current_sha256': sha256(current_few.encode()), 'archived_sha256': few['prompt_sha256'],
        'truncated_sha256': sha256(without_other.encode()), 'missing_example_ids_in_prior_loader': sorted(omitted),
        'current_cache_hits': {v: sum(ns['_phase3_cache_key'](r, v) in cache for r in dev)
                               for v in ('v1-zero', 'v2-fewshot', 'v3-cot')},
        'same_dev_sha256': few['rows_sha256'] == original['rows_sha256']}
    assert output['fewshot_integrity']['current_cache_hits']['v2-fewshot'] == 30
    save_json(args.output, output)
    print('Offline results written. Validation sizes:', {name: len(rows) for name, rows in split.items()}, flush=True)


if __name__ == '__main__':
    main()
