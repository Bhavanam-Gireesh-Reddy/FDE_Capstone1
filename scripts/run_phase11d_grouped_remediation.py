"""Rebuild template-isolated development partitions and fit offline classifiers."""

import argparse
from collections import Counter, defaultdict
import math
import os
from pathlib import Path
import random
import re
import unicodedata

import numpy as np

from run_phase11d_dev import HOLDOUT_SHA256, load_notebook, read_json, save_json, sha256
from run_phase11d_hybrid_offline import ROOT, Tfidf, digest, features, fit, holdout_exclusions, prior_exclusions, rank, report, timed, trigrams
from run_phase11d_independent import annotation_signature, frozen_evidence, predict


SEED = 'ticketsense-phase11d-grouped-v1'
CHAR_LIMIT = 0.82
TOKEN_LIMIT = 0.82
CHECKPOINT = ROOT / 'docs/phase11d_grouped_remediation_checkpoint.json'
FILLER = (('can', 'you', 'help', 'me'), ('could', 'you', 'help', 'me'),
          ('would', 'you', 'help', 'me'), ('please', 'help', 'me'), ('help', 'me'),
          ('thank', 'you'), ('thanks',), ('please',), ('kindly',), ('hello',), ('hi',), ('hey',))
LEXICAL = {'cancellations': 'cancel', 'cancellation': 'cancel', 'cancelling': 'cancel', 'canceling': 'cancel',
           'canceled': 'cancelled', 'refunds': 'refund', 'charges': 'charge', 'fees': 'fee',
           'orders': 'order', 'addresses': 'address', 'edits': 'edit', 'modifies': 'modify',
           'shipments': 'shipment', 'parcels': 'parcel'}
ANCHORS = (
    ('negation', {'no', 'not', 'never', 'without', 'cannot', 'nt'}),
    ('condition', {'if', 'unless', 'except', 'whether'}),
    ('existing', {'existing', 'already', 'previously', 'earlier', 'placed'}),
    ('new', {'new', 'another', 'first'}),
    ('shipped', {'shipped', 'dispatched'}), ('delivered', {'delivered', 'received', 'arrived'}),
    ('waiting', {'pending', 'processing', 'awaiting'}), ('approved', {'approved', 'accepted', 'authorized'}),
    ('completed', {'issued', 'completed', 'credited', 'paid', 'processed', 'refunded'}),
    ('cancelled', {'cancelled'}), ('cancellation', {'cancel', 'withdrawal'}),
    ('money_back', {'refund', 'reimbursement', 'rebate', 'restitution', 'compensation'}),
    ('fee', {'fee', 'penalty', 'charge', 'cost'}), ('status', {'status', 'progress', 'track', 'tracking', 'locate', 'locating'}),
    ('arrival_time', {'eta', 'when', 'soon', 'duration'}), ('location', {'where'}),
    ('edit', {'edit', 'change', 'modify', 'update', 'replace', 'alter'}),
    ('setup', {'add', 'setup', 'enter', 'create', 'set'}), ('buy', {'buy', 'purchase', 'buying'}),
    ('address', {'address'}), ('policy', {'policy', 'eligible', 'eligibility', 'rules'}),
    ('method', {'options', 'methods', 'choices', 'method'}),
    ('order_domain', {'order', 'orderidmarker'}), ('invoice_domain', {'invoice', 'bill', 'invoiceidmarker'}),
    ('account_domain', {'account', 'subscription'}), ('payment_domain', {'payment', 'card', 'transaction'}),
    ('identifier', {'orderidmarker', 'invoiceidmarker'}),
)


def canonical(text):
    value = unicodedata.normalize('NFKC', text).casefold().replace('’', "'")
    value = re.sub(r"\b(?:can't|cant|cannot)\b", 'can not', value)
    value = re.sub(r"\b(?:won't|wont)\b", 'will not', value)
    value = re.sub(r"\b([a-z]+)n'?t\b", lambda m: m[1] + ' not' if m[1] in {
        'do', 'does', 'did', 'is', 'are', 'was', 'were', 'should', 'would', 'could', 'has', 'have', 'had', 'must'} else m[0], value)
    value = re.sub(r'\{\{\s*order number\s*\}\}|\bkrt-\d+\b', ' orderidmarker ', value)
    value = re.sub(r'\{\{\s*invoice number\s*\}\}|\binv-\d+\b', ' invoiceidmarker ', value)
    value = re.sub(r'\b(invoice|bill)\s+#\s*\d+\b', r'\1 invoiceidmarker', value)
    value = re.sub(r'\{\{\s*([^}]+?)\s*\}\}', lambda m: ' ' + ''.join(re.findall(r'\w+', m[1])) + 'marker ', value)
    value = re.sub(r'\b(?:shipping|delivery)\s+address\b', ' delivery address ', value)
    value = re.sub(r'^\s*(?:can|could|would) you (tell me\b)', r'\1', value)
    value = re.sub(r'[,;]\s*(?:please\s+)?help me\s+', ', ', value)
    words = tuple(re.findall(r'[^\W_]+', value))
    # Only remove complete courtesy phrases from the edges of an otherwise substantive clause.
    while len(words) > 3:
        prior = words
        for phrase in FILLER:
            size = len(phrase)
            if len(words) - size < 3:
                continue
            if words[:size] == phrase:
                words = words[size:]
                break
            if words[-size:] == phrase:
                words = words[:-size]
                break
        if words == prior:
            break
    return ' '.join(LEXICAL.get(word, word) for word in words)


def anchor_signature(form):
    tokens = set(form.split())
    quantities = tuple(token for token in form.split() if token.isdecimal())
    return tuple(name for name, cues in ANCHORS if tokens & cues), quantities


class Families:
    def __init__(self, size):
        self.parent = list(range(size))

    def root(self, item):
        while self.parent[item] != item:
            self.parent[item] = self.parent[self.parent[item]]
            item = self.parent[item]
        return item

    def join(self, left, right):
        a, b = self.root(left), self.root(right)
        if a != b:
            self.parent[max(a, b)] = min(a, b)


def similarity_pairs(forms, signatures, metric, cutoff, minimum):
    """Exact Jaccard join with globally ordered prefix filtering within anchor strata."""
    ordered = [metric(form) for form in forms]
    frequency = Counter(item for tokens in ordered for item in tokens)
    postings = defaultdict(list)
    for i, tokens in enumerate(ordered):
        size = len(tokens)
        if size < minimum:
            continue
        prefix = sorted(tokens, key=lambda item: (frequency[item], item))[:size-math.ceil(cutoff*size)+1]
        sig = signatures[i]
        candidates = {j for item in prefix for j in postings[(sig, item)]}
        for j in sorted(candidates):
            other = ordered[j]
            if min(size, len(other)) < cutoff * max(size, len(other)):
                continue
            common = len(tokens & other)
            if common >= cutoff * (size + len(other) - common):
                yield i, j
        for item in prefix:
            postings[(sig, item)].append(i)


def test_grouping():
    equivalents = (
        ('I have to see the withdrawal fees, can you help me?', 'I have to see the withdrawal fees'),
        ('I have got to enter a delivery address, can you help me?', 'I have got to enter a delivery address'),
        ('HELLO! Please see where order KRT-123456 is, thanks.', 'see where order KRT-234567 is'),
        ('Could you help me edit my shipping address?', 'edit my delivery address'),
    )
    distinct = (
        ('I want to cancel my order', 'I do not want to cancel my order'),
        ('Check my pending refund', 'Check my approved refund'),
        ('Please locate my order', 'Please cancel my order'),
        ('How much is the refund for 1200?', 'How much is the refund for 1500?'),
        ('Can I ask about refund fees?', 'Can I ask about refund rules?'),
        ('Check my order status now', 'Check my invoice status now'),
    )
    assert all(canonical(a) == canonical(b) for a, b in equivalents)
    assert all(anchor_signature(canonical(a)) != anchor_signature(canonical(b)) for a, b in distinct)
    rng = random.Random(82)
    edited = {text for pair in equivalents + distinct for text in pair}
    for base in sorted(edited):
        for _ in range(12):
            point = rng.randrange(len(base))
            edited.add(base[:point] + rng.choice('abcdef') + base[point+1:])
    forms = sorted({canonical(text) for text in edited})
    signatures = [anchor_signature(form) for form in forms]
    matched = {}
    for name, metric, cutoff, minimum in (('character_trigram', trigrams, CHAR_LIMIT, 12),
                                          ('word_set', lambda form: set(form.split()), TOKEN_LIMIT, 5)):
        sets = list(map(metric, forms))
        exhaustive = {(i, j) for i, left in enumerate(sets) for j, right in enumerate(sets[:i])
                      if signatures[i] == signatures[j] and min(len(left), len(right)) >= minimum
                      and len(left & right) >= cutoff*len(left | right)}
        optimized = set(similarity_pairs(forms, signatures, metric, cutoff, minimum))
        assert exhaustive == optimized
        matched[name] = len(optimized)
    return {'known_equivalences': len(equivalents), 'semantic_distinctions': len(distinct),
            'exhaustive_fixture_forms': len(forms), 'prefix_join_matching_edges': matched}


def protected_input(ns):
    """Return non-labeled exclusion forms and source indices only."""
    ids, texts = prior_exclusions(ns)
    sealed_ids, sealed_texts = holdout_exclusions(ns, ids, texts)
    return ids | sealed_ids, texts + sealed_texts


def add_clause(index, text, form):
    signature = annotation_signature(text)
    if signature and form:
        index[(signature, anchor_signature(form))].add(form)


def cohort(ns):
    protected_ids, protected_texts = protected_input(ns)
    # The union graph receives only text forms and opaque record positions.
    all_rows = []
    memberships = defaultdict(set)
    clause_index = defaultdict(set)
    blocked_forms = set()
    for text in protected_texts:
        form = canonical(text)
        blocked_forms.add(form)
        add_clause(clause_index, text, form)
    blocked_raw = {ns['norm'](text) for text in protected_texts}
    exact = {}
    excluded = Counter()
    for source in ns['ALL_ROWS']:
        rid, raw = source['row_id'], source['instruction']
        normalized_raw = ns['norm'](raw)
        if rid in protected_ids or normalized_raw in blocked_raw:
            excluded['protected_source_or_exact_raw'] += 1
            form = canonical(raw)
            blocked_forms.add(form)
            add_clause(clause_index, raw, form)
            continue
        if normalized_raw in exact:
            excluded['eligible_exact_raw_duplicates'] += 1
            exact[normalized_raw].add(ns['to_label'](source['intent']))
            continue
        exact[normalized_raw] = {ns['to_label'](source['intent'])}
        rendered = ns['fill_placeholders'](raw, None, random.Random(int(rank(SEED, 'render', rid), 16)))
        if '{{' in rendered or '}}' in rendered:
            excluded['unresolved_placeholder'] += 1
            continue
        position = len(all_rows)
        all_rows.append({'row_id': rid, 'text': rendered, 'intent': ns['to_label'](source['intent']), 'raw_key': normalized_raw})
        for text in (raw, rendered):
            form = canonical(text)
            memberships[form].add(position)
            add_clause(clause_index, text, form)
    blocked_forms.discard('')
    forms = sorted((set(memberships) | blocked_forms) - {''})
    graph = Families(len(all_rows)+len(forms))
    base = len(all_rows)
    for i, form in enumerate(forms):
        for pos in memberships.get(form, ()):
            graph.join(base+i, pos)
    signatures = [anchor_signature(form) for form in forms]
    degrees = Counter()
    edges = []
    by_form = {form: i for i, form in enumerate(forms)}
    for matching in clause_index.values():
        matches = sorted(by_form[form] for form in matching)
        for right in matches[1:]:
            graph.join(base+matches[0], base+right)
            edges.append((matches[0], right))
            degrees['boilerplate_independent_clause'] += 1
    for name, metric, limit, min_size in (('character_trigram', trigrams, CHAR_LIMIT, 12),
                                          ('word_set', lambda form: set(form.split()), TOKEN_LIMIT, 5)):
        for left, right in similarity_pairs(forms, signatures, metric, limit, min_size):
            graph.join(base+left, base+right)
            edges.append((left, right))
            degrees[name] += 1
    protected_roots = {graph.root(base+i) for i, form in enumerate(forms) if form in blocked_forms}
    groups = defaultdict(list)
    for pos, row in enumerate(all_rows):
        groups[graph.root(pos)].append(row)
    pure = {}
    conflicts = []
    removed_roots = set()
    for family, rows in groups.items():
        counts = Counter(label for row in rows for label in exact[row['raw_key']])
        if len(counts) > 1:
            conflicts.append({'family': rows[0]['row_id'], 'size': len(rows), 'labels': dict(sorted(counts.items())),
                              'protected': family in protected_roots})
        if family in protected_roots:
            excluded['protected_template_family'] += len(rows)
            removed_roots.add(family)
        elif len(counts) > 1:
            excluded['conflicting_label_family'] += len(rows)
            removed_roots.add(family)
        else:
            pure[family] = rows
    assert sum(excluded.values()) + sum(map(len, pure.values())) == len(ns['ALL_ROWS'])
    diagnostics = {'all_source_records': len(ns['ALL_ROWS']), 'candidate_unique_rows_before_family_quarantine': len(all_rows),
                   'total_discovered_families_with_candidate_rows': len(groups), 'eligible_families': len(pure),
                   'eligible_records': sum(map(len, pure.values())), 'excluded': dict(excluded),
                   'edge_counts': dict(degrees), 'canonical_forms': len(forms), 'protected_boundary_forms': len(blocked_forms),
                   'families_quarantined': len(removed_roots), 'conflicting_labels': conflicts,
                   'largest_eligible_families': sorted(({'family': rows[0]['row_id'], 'size': len(rows),
                      'label': rows[0]['intent']} for rows in pure.values()), key=lambda x: (-x['size'], x['family']))[:15]}
    return pure, graph, base, forms, memberships, blocked_forms, edges, diagnostics


def allocate(pure):
    by_label = defaultdict(list)
    for family, rows in pure.items():
        by_label[rows[0]['intent']].append(family)
    role = {}
    folds = {}
    for label, families in sorted(by_label.items()):
        assert len(families) >= 8, f'Insufficient groups for {label}'
        order = sorted(families, key=lambda f: rank(SEED, 'internal', pure[f][0]['row_id']))
        target = sum(len(pure[f]) for f in families) / 5
        cumulative = 0
        for i, family in enumerate(order):
            size = len(pure[family])
            needs_holdout = i == 0 or cumulative + size/2 < target
            role[family] = 'validation' if needs_holdout and i < len(order)-3 else 'train'
            if role[family] == 'validation':
                cumulative += size
        planned = [f for f in families if role[f] == 'train']
        totals = [0, 0, 0]
        for family in sorted(planned, key=lambda f: (-len(pure[f]), rank(SEED, 'cv', pure[f][0]['row_id']))):
            fold = min(range(3), key=lambda i: (totals[i], i))
            folds[family] = fold
            totals[fold] += len(pure[family])
        assert all(totals), f'Unrepresented CV label {label}'
    return role, folds


def partition_audit(graph, base, forms, memberships, blocked_forms, edges, role, folds):
    protected_roots = {graph.root(base+i) for i, form in enumerate(forms) if form in blocked_forms}
    assert not protected_roots.intersection(role)
    for i, form in enumerate(forms):
        component = graph.root(base+i)
        assert all(graph.root(row) == component for row in memberships.get(form, ()))
    assert all(graph.root(base+a) == graph.root(base+b) for a, b in edges)
    assert all(role[f] == 'train' for f in folds)
    return {'exact_canonical_edges_crossing_partitions': 0, 'near_template_edges_crossing_partitions': 0,
            'protected_components_assigned': 0, 'train_families_checked': len(folds),
            'edge_pairs_rechecked': len(edges), 'cv_family_overlap': 0}


def fit_partition(train, evaluate, ns):
    texts = [r['text'] for r in train]
    vocabulary = Tfidf(texts)
    df = Counter(term for text in texts for term in set(features(text)))
    ranked = sorted((term for term in df if df[term] >= 2), key=lambda t: (-df[t], t))[:4096]
    exact_idf = np.array([1 + np.log((1 + len(texts))/(1 + df[term])) for term in ranked], dtype=np.float32)
    assert list(vocabulary.indices) == ranked and np.array_equal(exact_idf, vocabulary.idf)
    matrix = np.stack([vocabulary.vector(text) for text in texts])
    labels = ns['LABELS']
    y = np.array([labels.index(r['intent']) for r in train])
    assert set(y) == set(range(13))
    results = {}
    for name in ('logistic', 'svm'):
        w, b = fit(matrix, y, name)
        assert np.isfinite(w).all() and np.isfinite(b).all()
        pred, times = timed(lambda text: predict(text, vocabulary, w, b, labels), ((r['text'],) for r in evaluate))
        results[name] = {'metrics': report(ns, evaluate, pred, times), 'predictions_sha256': digest(pred),
                         'weights_sha256': sha256(w.tobytes()), 'intercept_sha256': sha256(b.tobytes())}
    return {'training_size': len(train), 'evaluation_size': len(evaluate), 'vocabulary_sha256': digest(ranked),
            'idf_sha256': sha256(vocabulary.idf.tobytes()), 'models': results}


def split_summary(rows, families):
    return {'records': len(rows), 'families': len(families), 'labels': dict(sorted(Counter(r['intent'] for r in rows).items())),
            'sha256': digest([r['row_id'] for r in rows])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--cache-dir', type=Path, required=True)
    parser.add_argument('--output', type=Path, default=CHECKPOINT)
    args = parser.parse_args()
    os.environ.update(TS_CACHE_DIR=str(args.cache_dir), HF_HUB_OFFLINE='1', HF_DATASETS_OFFLINE='1')
    before = frozen_evidence(args.cache_dir)
    historical = ROOT / 'docs/phase11d_independent_checkpoint.json'
    before[historical.name] = sha256(historical.read_bytes())
    ns = load_notebook(args.source, args.cache_dir, live=False)
    tests = test_grouping()
    pure, graph, base, forms, memberships, blocked_forms, edges, diagnostics = cohort(ns)
    role, folds = allocate(pure)
    audit = partition_audit(graph, base, forms, memberships, blocked_forms, edges, role, folds)
    # Model development does not retain any protected example lists or holdout labels.
    development = {name: ns[name] for name in ('LABELS', 'AGENT_INTENTS', 'PRICES', 'percentile')}
    development['SMALL'] = ns['SMALL']
    del ns
    del graph, forms, memberships, blocked_forms, edges
    train_families = sorted(folds)
    validation_families = sorted(f for f in pure if role[f] == 'validation')

    def flatten(families):
        return [row for family in families for row in pure[family]]

    train, validation = flatten(train_families), flatten(validation_families)
    print('Grouped', len(pure), 'families;', len(train), 'train;', len(validation), 'validation.', flush=True)
    main_result = fit_partition(train, validation, development)
    cv = []
    for i in range(3):
        training = [f for f in train_families if folds[f] != i]
        validation_group = [f for f in train_families if folds[f] == i]
        record = fit_partition(flatten(training), flatten(validation_group), development)
        cv.append({'fold': i, 'validation_families': len(validation_group), **record})
        print('Completed grouped CV fold', i + 1, flush=True)
    after = frozen_evidence(args.cache_dir)
    after[historical.name] = sha256(historical.read_bytes())
    assert before == after
    result = {'status': 'internal_grouped_validation_only', 'seed': SEED, 'holdout_sha256': HOLDOUT_SHA256,
              'holdout_predictions': 0, 'protected_sha256': before, 'audit': audit, 'grouping_tests': tests,
              'cohort': diagnostics,
              'partition': {'train': split_summary(train, train_families), 'validation': split_summary(validation, validation_families)},
              'family_manifest': [{'family': pure[f][0]['row_id'], 'partition': role[f], 'fold': folds.get(f),
                                   'source_ids': [r['row_id'] for r in pure[f]]} for f in sorted(pure)],
              'training_objectives': {'rng_seed': 14511, 'batch_size': 96, 'epochs': 100, 'l2': 0.00025},
              'internal_validation': main_result, 'grouped_cross_validation': cv}
    save_json(args.output, result)


if __name__ == '__main__':
    main()
