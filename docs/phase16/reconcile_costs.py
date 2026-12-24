"""Phase 16: total inference use, computed from the usage records. Offline and read-only.

Needs the private usage records, so it runs only on the author's machine:
  .FDE_Capstone/Scripts/python.exe -B docs/phase16/reconcile_costs.py
Writes docs/phase16/cost_reconciliation.json, which holds totals only (no messages, answers or IDs).
"""
import collections, json, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
PRICE = {'openai/gpt-oss-20b': (0.17, 0.36), 'openai/gpt-oss-120b': (0.33, 0.71)}   # USD per 1M tokens, notebook cell 0.5, list prices of 2026-12-08
read = lambda p: json.loads(p.read_text(encoding='utf-8'))
main = read(Path(tempfile.gettempdir()) / 'ticketsense_cache/inference_usage.json')['events']
a1 = read(ROOT / 'submission/phase14d/ticketsense_cache/inference_usage.json')['events']
assert len(main) == 559 and a1[:559] == main, 'The A1 record must begin with an exact copy of the main record'
new = a1[559:]                                                    # only these 73 were made by the A1 run
assert len(new) == 73
groups = {'Coursework: prompts, benchmarks, agents, API test (15-20 Dec)': main[:379], 'Research: extra prompt trials (20-21 Dec)': main[379:439],
          'Research: 120-ticket classifier comparison (21-22 Dec)': main[439:], 'Research: A1 live evaluation (23 Dec)': new}
def total(events):
    out = {}
    for m, (pi, po) in PRICE.items():
        ev = [e for e in events if e['model'] == m]; ok = [e for e in ev if e.get('prompt_tokens') is not None]
        i, o = sum(e['prompt_tokens'] for e in ok), sum(e['completion_tokens'] for e in ok)
        out[m] = {'attempts': len(ev), 'successful': len(ok), 'failed_usage_unknown': len(ev) - len(ok), 'input_tokens': i, 'output_tokens': o, 'tokens': i + o, 'list_price_usd': round((i * pi + o * po) / 1e6, 8)}
    out['total'] = {k: round(sum(out[m][k] for m in PRICE), 8) for k in next(iter(out.values()))}; return out
rows = {k: total(v) for k, v in groups.items()}; everything = total(main + new)
for k in everything['total']: assert abs(sum(r['total'][k] for r in rows.values()) - everything['total'][k]) < 1e-7
recorded = read(ROOT / 'docs/phase12_metrics.json')
for m, r in recorded['usage']['through API validation'].items():
    assert (r['attempts'], r['input'], r['output']) == tuple(rows[next(iter(rows))][m][k] for k in ('attempts', 'input_tokens', 'output_tokens')) and abs(r['estimated_usd'] - rows[next(iter(rows))][m]['list_price_usd']) < 1e-8
test = recorded['official_test']; chosen = test['openai/gpt-oss-20b']; agent = recorded['remediation_same_set']['tokens']
agent_usd = (agent['prompt_tokens'] * .33 + agent['completion_tokens'] * .71) / 1e6
projection = {'warning': 'Projections from test averages at list price. Not measured traffic. Kartly and its 5,000 tickets a day are fictional.',
  'classifier_only_20b': {'per_1000': round(chosen['cost_per_1k'], 6), 'per_5000': round(chosen['cost_per_1k'] * 5, 6), 'tokens_per_5000': round(chosen['tokens_per_ticket'] * 5000)},
  'classifier_only_120b': {'per_1000': round(test['openai/gpt-oss-120b']['cost_per_1k'], 6), 'per_5000': round(test['openai/gpt-oss-120b']['cost_per_1k'] * 5, 6)},
  'b0_agent_120b': {'per_1000_agent_tickets': round(agent_usd / 32 * 1000, 6), 'tokens_per_agent_ticket': round(agent['tokens'] / 32, 1), 'calls_per_agent_ticket': round(agent['calls'] / 32, 2)}}
limit = {'observed_free_tier_per_model': {'requests_per_day': 100, 'tokens_per_day': 200000}, 'local_guard_per_model': {'requests_per_24h': 90, 'tokens_per_24h': 180000}}
limit['most_classifications_per_day_by_tokens'] = int(200000 // chosen['tokens_per_ticket']); limit['most_classifications_per_day_by_requests'] = 100
out = {'prices_usd_per_million': {m: dict(zip(('input', 'output'), p)) for m, p in PRICE.items()}, 'groups': rows, 'all_live_inference': everything,
  'failed_attempts': dict(collections.Counter(e['status'] for e in main + new if e.get('prompt_tokens') is None)), 'actual_charges': 'Not known. No invoice or billing page was checked. The account used the free tier.',
  'model_list_requests': 'Not recorded in the usage record, because they use no tokens. The two final notebook runs on 23 December each made one.', 'projection': projection, 'capacity': limit}
(Path(__file__).parent / 'cost_reconciliation.json').write_text(json.dumps(out, indent=1) + '\n', encoding='utf-8', newline='\n')
for k, r in {**rows, 'ALL': everything}.items(): print(k, r['total'])
print(everything); print(projection); print(limit)
