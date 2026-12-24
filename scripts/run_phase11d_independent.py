"""Audit and freeze the selected SVM, then score the committed holdout once."""

import argparse
from collections import Counter, defaultdict
import inspect
import json
import math
import os
from pathlib import Path
import re

import numpy as np

from run_phase11d_dev import HOLDOUT_SHA256, SOURCE_SHA256, load_notebook, read_json, save_json, sha256
from run_phase11d_hybrid_offline import (ROOT, SEED, Tfidf, TemplateIndex, digest, features,
    fit, holdout_manifest, make_split, prior_exclusions, rank, report, skeleton, timed, trigrams)


CHECKPOINT = ROOT / 'docs/phase11d_independent_checkpoint.json'
MODEL = ROOT / 'docs/phase11d_svm_frozen_model.npz'
PRIOR = ROOT / 'docs/phase11d_hybrid_results.json'
IDENTITY = 'phase11d-svm-tfidf-v1'
POLICY = 'phase11d-v1-zero-svm-agreement-v1'


def path_sha(path):
    return sha256(path.read_bytes())


def frozen_evidence(cache_dir):
    paths = [ROOT / 'TicketSense_Final.ipynb', ROOT / 'ReferenceNotebookForTicketsense.ipynb',
             ROOT / 'docs/phase10a_small_checkpoint.json', ROOT / 'docs/phase10b_large_checkpoint.json',
             ROOT / 'docs/phase11_api_checkpoint.json', ROOT / 'docs/phase11d_dev_checkpoint.json', PRIOR]
    paths.extend(cache_dir / name for name in ('llm_cache.json', 'inference_usage.json', 'phase3_dev_progress.json'))
    return {p.name: path_sha(p) for p in paths}


def code_hashes():
    scripts = ROOT / 'scripts'
    return {name: path_sha(scripts / name) for name in ('run_phase11d_dev.py', 'run_phase11d_hybrid_offline.py',
                                                        'run_phase11d_independent.py')}


def annotation_signature(text):
    """Audit long shared clauses despite boilerplate politeness variations."""
    text = skeleton(text)
    text = re.sub(r'\b(?:please|thanks|hello|hi|kindly|could you|can you|would you|help me|thank you)\b', ' ', text)
    words = text.split()
    return ' '.join(words) if len(words) >= 6 else None


def audit_templates(ns, split, holdout):
    source_ids, historical_texts = prior_exclusions(ns)
    protected_ids = source_ids | {r['row_id'] for r in holdout}
    protected_texts = historical_texts + [r[k] for r in holdout for k in ('normalized_raw', 'text')]
    protected = TemplateIndex()
    training = TemplateIndex()
    for text in protected_texts:
        protected.add(skeleton(text))
    short_groups = defaultdict(list)
    for subset in split:
        for row in split[subset]:
            assert row['row_id'] not in protected_ids
            for text in (row['raw'], row['text']):
                form = skeleton(text)
                assert not protected.match(form), f'{subset} intersects protected template index'
                if subset == 'train':
                    training.add(form)
            sig = annotation_signature(row['text'])
            if sig:
                short_groups[sig].append((subset, row['intent']))
    for row in split['validation']:
        assert all(not training.match(skeleton(text)) for text in (row['raw'], row['text']))

    shared = sum(len({subset for subset, _ in group}) > 1 for group in short_groups.values())
    conflicts = sum(len({intent for _, intent in group}) > 1 for group in short_groups.values())
    train_signatures = {annotation_signature(r['text']) for r in split['train']} - {None}
    holdout_signatures = {annotation_signature(r['text']) for r in holdout} - {None}
    held_out_shared = len(train_signatures & holdout_signatures)

    # Inspect the nearest remaining lexical neighborhoods without using protected labels.
    neighborhoods = Counter()
    validation_review = []
    training_forms = [trigrams(skeleton(row['text'])) for row in split['train']]
    for row in split['validation']:
        form = trigrams(skeleton(row['text']))
        similarities = [len(form & candidate) / len(form | candidate) for candidate in training_forms]
        neighbor = max(range(len(similarities)), key=similarities.__getitem__)
        resemblance = similarities[neighbor]
        nearest_row = split['train'][neighbor]
        if resemblance >= 0.70:
            relation = 'same_label' if nearest_row['intent'] == row['intent'] else 'different_label'
            neighborhoods[relation] += 1
            validation_review.append({'validation_source_id': row['row_id'], 'training_source_id': nearest_row['row_id'],
                                      'shared_trigram_fraction': round(resemblance, 6), 'label_relation': relation})
    return {'zero_protected_source_or_template_matches_at_0.82': True, 'zero_cross_split_trigram_matches_at_0.82': True,
            'long_clause_collisions_across_train_and_validation': shared,
            'long_clause_collisions_across_train_and_holdout': held_out_shared,
            'long_clause_conflicting_labels': conflicts, 'nearest_validation_trigram_0.70_to_0.82': dict(neighborhoods),
            'validation_review': validation_review}


def training_audit(ns, split):
    texts = [r['text'] for r in split['train']]
    vectorizer = Tfidf(texts)
    labels = ns['LABELS']
    assert len(labels) == len(set(labels)) == 13
    # Recompute vocabulary and document frequencies directly from the training instructions.
    counts = Counter()
    for text in texts:
        counts.update(set(features(text)))
    chosen = sorted((term for term in counts if counts[term] >= 2), key=lambda t: (-counts[t], t))[:4096]
    assert list(vectorizer.indices) == chosen
    expected_idf = np.array([1 + math.log((1 + len(texts)) / (1 + counts[t])) for t in chosen], dtype=np.float32)
    assert np.array_equal(vectorizer.idf, expected_idf)

    x = np.stack([vectorizer.vector(text) for text in texts])
    y = np.array([labels.index(r['intent']) for r in split['train']])
    w, b = fit(x, y, 'svm')
    assert all(np.isfinite(v).all() for v in (x, expected_idf, w, b))
    assert w.shape == (4096, 13) and b.shape == (13,)

    # Instrument an independent reproduction of the same fixed optimizer.
    signs = np.eye(13, dtype=np.float32)[y] * 2 - 1
    ref_w, ref_b = np.zeros_like(w), np.zeros_like(b)
    generator = np.random.default_rng(14511)
    trace = []

    def record(epoch):
        score = x @ ref_w + ref_b
        hinge = np.maximum(0, 1 - score * signs).sum(axis=1).mean()
        objective = float(hinge + 0.00025/2 * np.sum(ref_w**2))
        trace.append({'epoch': epoch, 'objective': objective, 'train_correct': int((score.argmax(axis=1) == y).sum())})

    record(0)
    for epoch in range(100):
        order = generator.permutation(len(y))
        for start in range(0, len(y), 96):
            rows = order[start:start+96]
            batch, target = x[rows], signs[rows]
            grad = np.where((batch @ ref_w + ref_b) * target < 1, -target, 0)
            step = 1.0/(1.0 + epoch/40)
            ref_w -= step*((batch.T @ grad)/len(rows) + 0.00025*ref_w)
            ref_b -= step*grad.mean(axis=0)
        if epoch + 1 in (25, 50, 75, 100):
            record(epoch+1)
    assert np.array_equal(w, ref_w) and np.array_equal(b, ref_b)
    assert trace[-1]['objective'] < trace[0]['objective'] / 2
    assert trace[-1]['objective'] <= trace[-2]['objective'] * 1.05
    return vectorizer, w, b, trace


def predict(text, vectorizer, w, b, labels):
    vector = vectorizer.vector(text)
    scores = vector @ w + b
    assert np.isfinite(scores).all()
    intent = labels[int(np.argmax(scores))]
    return {'intent': intent, 'valid': True, 'confidence': 'high',
            'needs_human': intent == 'OTHER', 'prompt_tokens': 0, 'completion_tokens': 0}


def frozen_agreement(llm, local):
    if (llm['valid'] and local['valid'] and llm['confidence'] == local['confidence'] == 'high'
            and not llm['needs_human'] and not local['needs_human'] and llm['intent'] == local['intent']):
        return dict(llm)
    return dict(llm, confidence='low', needs_human=True)


def wilson(successes, n):
    p = successes/n
    z = 1.959963984540054
    divisor = 1 + z*z/n
    center = (p + z*z/(2*n))/divisor
    radius = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n))/divisor
    return [max(0, center-radius), min(1, center+radius)]


def freeze(ns, cache_dir):
    assert not CHECKPOINT.exists() and not MODEL.exists(), 'Existing independent freeze must be preserved'
    split, rejects = make_split(ns)
    previous = read_json(PRIOR)
    assert all(previous['splits'][name]['sha256'] == digest(rows) for name, rows in split.items())
    holdout = holdout_manifest(ns, *prior_exclusions(ns))
    integrity = audit_templates(ns, split, holdout)
    vocabulary, w, b, trace = training_audit(ns, split)
    labels = ns['LABELS']
    results, times = timed(lambda t: predict(t, vocabulary, w, b, labels), ((r['text'],) for r in split['validation']))
    validation = report(ns, split['validation'], results, times)
    for key in ('correct', 'macro', 'per_label', 'confusion', 'incorrect_agent_eligibility'):
        assert validation[key] == previous['validation']['svm'][key], key
    result = {'status': 'audit_pending', 'candidate_id': IDENTITY, 'numpy_version': np.__version__,
              'parameter_sha256': {name: sha256(array.tobytes()) for name, array in
                                    [('idf', vocabulary.idf), ('weights', w), ('intercept', b)]},
              'vocabulary_sha256': digest(list(vocabulary.indices)), 'label_map_sha256': digest(labels),
              'decision_source_sha256': sha256(inspect.getsource(predict).encode()),
              'source_data_sha256': SOURCE_SHA256, 'holdout_sha256': HOLDOUT_SHA256, 'code_sha256': code_hashes(),
              'holdout_policy': {'minimum_correct': 103, 'engineering_correct': 108, 'stretch_correct': 114,
                                 'comparative_gain_requires_paired_baseline': True},
              'hybrid': {'id': POLICY, 'rule_sha256': sha256(inspect.getsource(frozen_agreement).encode()),
                         'llm_model': ns['SMALL'], 'llm_prompt_sha256': sha256(ns['PROMPTS']['v1-zero'].encode()),
                         'policy': 'Retain the LLM label. If either classifier abstains or labels differ, escalate; otherwise preserve existing routing.'},
              'audit': {**integrity, 'training_objective': trace, 'independent_reproduction_exact': True,
                        'train_only_vocabulary_and_idf_verified': True, 'split_seed': SEED,
                        'rng_seed': 14511, 'batch_size': 96, 'epochs': 100, 'l2': 0.00025,
                        'split_manifests': previous['splits'], 'row_rejections': rejects,
                        'validation_reproduction': validation},
              'protected_sha256': frozen_evidence(cache_dir)}
    if any(integrity[key] for key in ('long_clause_collisions_across_train_and_validation',
                                      'long_clause_collisions_across_train_and_holdout',
                                      'long_clause_conflicting_labels')):
        result.update(status='audit_blocked', model_file=None, holdout_scored=False,
                      blocker='Boilerplate-normalized clause overlap or conflicting labels')
        save_json(CHECKPOINT, result)
        print('Stopped before model freeze or holdout scoring: template audit failed.')
        return
    np.savez(MODEL, terms=np.array(list(vocabulary.indices)), idf=vocabulary.idf, weights=w, intercept=b,
             labels=np.array(labels))
    result.update(status='frozen_unscored', model_file=MODEL.name, model_sha256=path_sha(MODEL))
    save_json(CHECKPOINT, result)
    print('Model and agreement policy frozen. Holdout remains unscored.')


def evaluate(ns, cache_dir):
    result = read_json(CHECKPOINT)
    assert result['status'] == 'frozen_unscored', 'The existing holdout outcome must be preserved'
    assert result['model_sha256'] == path_sha(MODEL) and result['code_sha256'] == code_hashes()
    assert result['protected_sha256'] == frozen_evidence(cache_dir)
    assert result['hybrid']['rule_sha256'] == sha256(inspect.getsource(frozen_agreement).encode())
    with np.load(MODEL, allow_pickle=False) as stored:
        labels = stored['labels'].tolist()
        assert labels == ns['LABELS'] and digest(labels) == result['label_map_sha256']
        vocabulary = Tfidf.__new__(Tfidf)
        terms = stored['terms'].tolist()
        assert digest(terms) == result['vocabulary_sha256']
        vocabulary.indices = {term: i for i, term in enumerate(terms)}
        vocabulary.idf, w, b = stored['idf'], stored['weights'], stored['intercept']
    rows = holdout_manifest(ns, *prior_exclusions(ns))
    assert result['holdout_sha256'] == digest(rows) == HOLDOUT_SHA256
    predictions, times = timed(lambda t: predict(t, vocabulary, w, b, labels), ((r['text'],) for r in rows))
    metrics = report(ns, rows, predictions, times)
    metrics['accuracy_wilson_95'] = wilson(metrics['correct'], metrics['n'])
    for label, stats in metrics['per_label'].items():
        true_positive = metrics['confusion'][label][label]
        denominator = sum(row[label] for row in metrics['confusion'].values())
        stats['recall_wilson_95'] = wilson(true_positive, stats['support'])
        stats['precision_wilson_95'] = wilson(true_positive, denominator) if denominator else None
    result.update(status='scored', metrics=metrics, predictions=[{
        'ticket_id': row['ticket_id'], 'expected': row['intent'], 'text_sha256': sha256(row['text'].encode()),
        'prediction': pred['intent'], 'needs_human': pred['needs_human'], 'valid': pred['valid'], 'latency_ms': t,
    } for row, pred, t in zip(rows, predictions, times, strict=True)])
    assert result['protected_sha256'] == frozen_evidence(cache_dir)
    save_json(CHECKPOINT, result)
    print(f'Frozen holdout scored once: {metrics["correct"]}/{metrics["n"]}.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--freeze', action='store_true')
    mode.add_argument('--evaluate', action='store_true')
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--cache-dir', type=Path, required=True)
    args = parser.parse_args()
    os.environ.update(TS_CACHE_DIR=str(args.cache_dir), HF_HUB_OFFLINE='1', HF_DATASETS_OFFLINE='1')
    ns = load_notebook(args.source, args.cache_dir, live=False)
    if args.freeze:
        freeze(ns, args.cache_dir)
    else:
        evaluate(ns, args.cache_dir)


if __name__ == '__main__':
    main()
