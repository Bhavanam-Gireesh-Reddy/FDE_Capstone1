"""One authorized reconstruction, then a single offline holdout pass."""

import argparse
import inspect
import os
from pathlib import Path

import numpy as np

import run_phase11d_grouped_remediation as groups
import run_phase11d_independent as audit
from run_phase11_api_validation import fmt_ist, quota_snapshot
from run_phase11d_dev import HOLDOUT_SHA256, SOURCE_SHA256, load_notebook, read_json, save_json, sha256
from run_phase11d_hybrid_offline import ROOT, Tfidf, digest, fit, holdout_manifest, prior_exclusions, report, timed


DOCS = ROOT / 'docs'
MODEL = DOCS / 'phase11d_grouped_svm.npz'
MANIFEST = DOCS / 'phase11d_grouped_svm_manifest.json'
RESULT = DOCS / 'phase11d_grouped_independent_checkpoint.json'


def evidence(cache_dir):
    hashes = audit.frozen_evidence(cache_dir)
    hashes[audit.CHECKPOINT.name] = audit.path_sha(audit.CHECKPOINT)
    return hashes


def baseline_plan(ns, rows, cache_dir):
    version = 'v1-zero'
    plan = ns['_phase3_budget'](rows, version)
    keys = [ns['_phase3_cache_key'](r, version) for r in rows]
    assert len(set(keys)) == 120
    plan['ordered_key_digest'] = digest(keys)
    plan['as_of'] = fmt_ist()
    plan['rolling'] = quota_snapshot(cache_dir / 'inference_usage.json')
    plan['next_ticket'] = ns['_phase3_budget'](rows[:1], version)
    return plan


def freeze(ns, cache_dir, prior):
    assert not any(p.exists() for p in (MODEL, MANIFEST, RESULT))
    assert groups.test_grouping() == prior['grouping_tests']
    pure, graph, base, forms, members, blocked, edges, diagnostics = groups.cohort(ns)
    roles, folds = groups.allocate(pure)
    assert diagnostics == prior['cohort']
    assert groups.partition_audit(graph, base, forms, members, blocked, edges, roles, folds) == prior['audit']
    families = [{'family': pure[f][0]['row_id'], 'partition': roles[f], 'fold': folds.get(f),
                 'source_ids': [r['row_id'] for r in pure[f]]} for f in sorted(pure)]
    assert families == prior['family_manifest']
    partitions = {}
    for name in ('train', 'validation'):
        ids = sorted(f for f in pure if roles[f] == name)
        partitions[name] = [row for f in ids for row in pure[f]]
        assert groups.split_summary(partitions[name], ids) == prior['partition'][name]
    train = partitions['train']
    labels = ns['LABELS']
    reference = prior['internal_validation']
    expected = reference['models']['svm']
    vocab = Tfidf([r['text'] for r in train])
    terms = list(vocab.indices)
    assert digest(terms) == reference['vocabulary_sha256']
    assert sha256(vocab.idf.tobytes()) == reference['idf_sha256']
    x = np.stack([vocab.vector(r['text']) for r in train])
    y = np.array([labels.index(r['intent']) for r in train])
    print('Grouping, partitions and training-only features verified.', flush=True)
    w, b = fit(x, y, 'svm')
    assert sha256(w.tobytes()) == expected['weights_sha256']
    assert sha256(b.tobytes()) == expected['intercept_sha256']
    validation = partitions['validation']
    preds = [audit.predict(r['text'], vocab, w, b, labels) for r in validation]
    assert digest(preds) == expected['predictions_sha256']
    assert sum(r['intent'] == p['intent'] for r, p in zip(validation, preds, strict=True)) == 4482
    assert evidence(cache_dir) == prior['protected_sha256']
    with MODEL.open('xb') as f:
        np.savez(f, terms=np.array(terms), labels=np.array(labels), idf=vocab.idf, weights=w, intercept=b)
    historical = read_json(audit.CHECKPOINT)
    hybrid = historical['hybrid']
    assert sha256(inspect.getsource(audit.frozen_agreement).encode()) == hybrid['rule_sha256']
    assert sha256(ns['PROMPTS']['v1-zero'].encode()) == hybrid['llm_prompt_sha256']
    manifest = dict(candidate=prior['candidate_recommendation']['candidate_id'], model_sha256=audit.path_sha(MODEL),
                    numpy=np.__version__, dataset_sha256=SOURCE_SHA256, holdout_sha256=HOLDOUT_SHA256,
                    historical_checkpoint_sha256=audit.path_sha(groups.CHECKPOINT),
                    code_sha256=audit.code_hashes(), grouping_sha256=prior['runner_sha256'],
                    evaluation_script_sha256=audit.path_sha(Path(__file__)),
                    split_seed=prior['seed'], partitions=prior['partition'], family_sha256=digest(families),
                    hyperparameters=prior['training_objectives'], learning_rate='1/(1+epoch/40)',
                    objective='one-vs-rest linear hinge with L2 weights and unregularized intercept',
                    labels=labels, label_sha256=digest(labels), agent_intents=ns['AGENT_INTENTS'],
                    vocabulary_sha256=reference['vocabulary_sha256'], idf_sha256=reference['idf_sha256'],
                    weights_sha256=expected['weights_sha256'], intercept_sha256=expected['intercept_sha256'],
                    validation_predictions_sha256=expected['predictions_sha256'],
                    decision='First argmax in label order. Fixed high confidence. OTHER escalates. Only four agent intents can enter agent routing.',
                    hybrid=hybrid, thresholds=historical['holdout_policy'],
                    safety='No increase in wrong admissions, wrong eligible workflows or invalids. Zero new incorrect cancellation or refund initiation routes. Review coverage loss over five percentage points.',
                    one_authorized_refit_verified=True, overlap_audit=prior['audit'])
    manifest['identity_sha256'] = digest(manifest)
    save_json(MANIFEST, manifest)
    print('All reference hashes matched. Model and policy frozen.', flush=True)


def score_once(ns, cache_dir, prior):
    manifest = read_json(MANIFEST)
    expected = manifest.pop('identity_sha256')
    assert digest(manifest) == expected
    assert manifest['model_sha256'] == audit.path_sha(MODEL)
    assert manifest['evaluation_script_sha256'] == audit.path_sha(Path(__file__))
    assert manifest['historical_checkpoint_sha256'] == audit.path_sha(groups.CHECKPOINT)
    with np.load(MODEL, allow_pickle=False) as frozen:
        vocab = Tfidf.__new__(Tfidf)
        vocab.indices = {term: i for i, term in enumerate(frozen['terms'].tolist())}
        vocab.idf = frozen['idf']
        w, b, labels = frozen['weights'], frozen['intercept'], frozen['labels'].tolist()
    assert labels == ns['LABELS'] == manifest['labels']
    assert digest(list(vocab.indices)) == manifest['vocabulary_sha256']
    for name, array in [('weights', w), ('intercept', b), ('idf', vocab.idf)]:
        assert sha256(array.tobytes()) == manifest[name + '_sha256']
    rows = holdout_manifest(ns, *prior_exclusions(ns))
    assert digest(rows) == manifest['holdout_sha256'] == HOLDOUT_SHA256
    plan = baseline_plan(ns, rows, cache_dir)
    with RESULT.open('x', encoding='utf-8') as f:
        f.write('{"status":"evaluation_started"}')
    predictions, durations = timed(lambda text: audit.predict(text, vocab, w, b, labels),
                                    ((row['text'],) for row in rows))
    records = [dict(ticket_id=row['ticket_id'], text_sha256=sha256(row['text'].encode()),
                    gold=row['intent'], prediction=pred['intent'], valid=pred['valid'],
                    confidence=pred['confidence'], needs_human=pred['needs_human'],
                    agent_eligible=pred['intent'] in ns['AGENT_INTENTS'] and not pred['needs_human'],
                    latency_ms=ms) for row, pred, ms in zip(rows, predictions, durations, strict=True)]
    result = dict(status='predictions_saved', predictions=records, predictions_sha256=digest(predictions),
                  manifest_sha256=audit.path_sha(MANIFEST), holdout_sha256=digest(rows), baseline_plan=plan)
    save_json(RESULT, result)
    metrics = report(ns, rows, predictions, durations)
    metrics['accuracy_wilson_95'] = audit.wilson(metrics['correct'], len(rows))
    metrics['missed_admissions'] = sum(r['gold'] in ns['AGENT_INTENTS'] and not r['agent_eligible'] for r in records)
    metrics['array_bytes'] = w.nbytes + b.nbytes + vocab.idf.nbytes
    metrics['total_local_ms'] = sum(durations)
    assert evidence(cache_dir) == prior['protected_sha256']
    result.update(status='scored_once', metrics=metrics, protected_hashes_verified=True,
                  targets={str(k): metrics['correct'] >= k for k in (103, 108, 114)},
                  paired_safety_and_gain='pending original SMALL predictions')
    save_json(RESULT, result)
    print('First evaluation saved:', metrics['correct'], '/', len(rows))


def main():
    if not __debug__:
        raise RuntimeError('Integrity checks require assertions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', required=True, type=Path)
    parser.add_argument('--cache-dir', required=True, type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--freeze', action='store_true')
    mode.add_argument('--score', action='store_true')
    args = parser.parse_args()
    os.environ.update(TS_CACHE_DIR=str(args.cache_dir), HF_HUB_OFFLINE='1', HF_DATASETS_OFFLINE='1')
    prior = read_json(groups.CHECKPOINT)
    assert not RESULT.exists() and prior['holdout_predictions'] == 0
    assert read_json(audit.CHECKPOINT)['holdout_scored'] is False
    assert evidence(args.cache_dir) == prior['protected_sha256']
    assert audit.path_sha(Path(groups.__file__)) == prior['runner_sha256']
    assert audit.code_hashes() == read_json(audit.CHECKPOINT)['code_sha256']
    ns = load_notebook(args.source, args.cache_dir, live=False)
    if args.freeze:
        freeze(ns, args.cache_dir, prior)
    else:
        score_once(ns, args.cache_dir, prior)


if __name__ == '__main__':
    main()
