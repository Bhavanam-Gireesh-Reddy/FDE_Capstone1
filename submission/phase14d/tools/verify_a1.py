"""Independent offline check of the A1 run. Replays saved answers with no client and recomputes every figure.
Written while the run was in progress, before any score was read. usage: verify_a1.py [RUN_DIR]"""
import collections, contextlib, io, json, os, re, runpy, statistics, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]; RUN = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]).resolve(); os.chdir(ROOT)
sys.path[:0] = [str(ROOT), str(ROOT / 'docs/phase14b/checks')]
from common import ns, LARGE, SMALL, run
import socket; connect = socket.socket.connect
with contextlib.redirect_stdout(io.StringIO()): lit = runpy.run_path('docs/phase14b/checks/a1_contract.py')['lit']
socket.socket.connect = connect      # that script also blocks local sockets, which the in-process API tests need
from experiments.phase13.architectures import A1
A = A1.runtime('A1'); A['DB'], A['ORDERS'] = ns['DB'], ns['ORDERS']
W = RUN / 'ticketsense_cache'; load = lambda n: json.loads((W / n).read_text(encoding='utf-8'))
res, cache, events = load('a1_result.json'), load('llm_cache.json'), load('inference_usage.json')['events']
rows, new = {r['ticket_id']: r for r in res['rows']}, events[559:]
turns = []
def call(messages, model, json_mode=True, max_tokens=800, call_id=None, use=None):
    hit = cache[ns['_cache_key'](model, messages, json_mode, max_tokens)]
    if model == LARGE: turns.append(hit)
    return dict(hit, model=model, cached=True, tokens=hit['prompt_tokens'] + hit['completion_tokens'])
T, out, same, mism = ns['AGENT_SET'], [], 0, []
for t in T:
    r = rows[t['ticket_id']]; ns['reset_db']()
    if r['raw']['decided_by'] in ('fallback: APIConnectionError', 'fallback: APITimeoutError', 'fallback: InternalServerError', 'fallback: RequestTooLarge'):
        out.append((t, None, None, r)); continue
    raw = A['run_agent'](t['text'], LARGE, call=call); final = A['gate'](raw, t['intent'])
    ok = raw.model_dump() == r['raw'] and final.model_dump() == r['final'] and r['gold'] == ns['expected_action'](t['intent'], ns['ORDERS'].get(t['order_id'])); same += ok
    if not ok: mism.append(t['ticket_id'])
    out.append((t, raw, final, r))
ns['reset_db'](); ticket_turns = list(turns)
gold = lambda r: r['gold']; R = res['rows']; n = len(R); hit = [r for r in R if r['final']['action'] == gold(r)]
print(f'replayed identically {same}/{n}; mismatches {mism}; not replayable (transport or size failure): {sum(o[1] is None for o in out)}')
print(f'GATED {len(hit)}/{n} = {len(hit) / n:.2%}   RAW {sum(r["raw"]["action"] == gold(r) for r in R)}/{n}   report {({k: v for k, v in res["report"].items() if k != "tokens"})}')
print('by intent', {i: f"{sum(r in hit for r in R if r['intent'] == i)}/{sum(r['intent'] == i for r in R)}" for i in ns['AGENT_INTENTS']})
flagged = [r for r in R if r['problems']]
print('flagged', len(flagged), '| flagged with the right action', sum(r['raw']['action'] == gold(r) for r in flagged), '| flagged but true by the grader and accepted by the course checks',
      [t['ticket_id'] for t, raw, _, r in out if raw and r['problems'] and not lit(raw, t['intent']) and not ns['wrong_facts'](raw.reply, t['order_id'])])
print('unverified sent', [r['ticket_id'] for r in R if r['unverified']], '| policy violations', [r['ticket_id'] for r in R if r['policy_violation']],
      '| recomputed', [t['ticket_id'] for t, _, f, r in out if ns['wrong_facts'](r['final']['reply'], t['order_id']) or ns['breaks_policy'](r['final']['action'], ns['ORDERS'].get(t['order_id']), t['intent'])])
print('orders changed', {r['ticket_id']: r['change_requested'] for r in R if r['changed_orders']}, '| decided_by', dict(collections.Counter(r['raw']['decided_by'] for r in R)))
print('course checks alone, same answers', sum(('ESCALATE' if raw is None or lit(raw, t['intent']) else raw.action) == gold(r) for t, raw, _, r in out), '/', n, '(diagnosis only)')
print('misses'); [print('  ', r['ticket_id'], r['intent'], 'gold', gold(r), '| raw', r['raw']['action'], '| final', r['final']['action'], '|', r['problems'][:1] or r['raw']['decided_by']) for r in R if r not in hit]
# API tests from the saved answers, with A1 in the official service.
import types
def refused(**k): raise RuntimeError('no client')
refused._quota_guarded = True; ns['client'] = types.SimpleNamespace(chat=types.SimpleNamespace(completions=types.SimpleNamespace(create=refused)))
ns.update(llm=call, WINNER='v1-zero', CHOSEN_MODEL=SMALL, AGENT_MODEL=LARGE, **{k: A[k] for k in ('AgentResult', 'run_agent', 'verify', 'gate', 'guarded_agent')})
for c in ('phase7-agent-audit', 'sta-043', 'sta-045'): run(c)
ns['SHOW_LOGS'] = False; turns.clear(); print('live happy path', res['happy'])
ship = next(o for o in ns['ORDER_IDS'] if ns['ORDERS'][o]['status'] == 'shipped'); ns['reset_db']()
raw = A['run_agent'](f'Where is my order {ship}? Please track it.', LARGE, call=call); happy_turns = list(turns); f = A['gate'](raw, 'track_order')
print('happy raw', raw.action, '| id in reply', ship in raw.reply, '| problems', A['verify'](raw, 'track_order'), '| final', f.action, '| reply:', re.sub(r'\d', '#', raw.reply))
b = io.StringIO()
with contextlib.redirect_stdout(b): api = ns['run_official_api_tests'](live=True)
print('API tests replayed', api, [l for l in b.getvalue().splitlines() if l.startswith('FAIL')])
P = ns['PRICES'][LARGE]
for name, z in (('32 tickets', ticket_turns), ('happy path', happy_turns)):
    i, c = sum(h['prompt_tokens'] for h in z), sum(h['completion_tokens'] for h in z); print(name, 'turns', len(z), 'tokens', i, '+', c, '=', i + c, f"USD {(i * P['input'] + c * P['output']) / 1e6:.4f}", 'median latency ms', statistics.median(h['latency_ms'] for h in z) if z else '-')
print('usage events', len(new), dict(collections.Counter((e['model'][-4:], e['status']) for e in new)), 'tokens', sum(e.get('prompt_tokens', 0) + e.get('completion_tokens', 0) for e in new), '| turns match events', sorted((h['prompt_tokens'], h['completion_tokens']) for h in ticket_turns + happy_turns) == sorted((e['prompt_tokens'], e['completion_tokens']) for e in new if e['status'] == 'success'))
print('active minutes', round((new[-1]['finished'] - new[0]['started']) / 60, 1), time.strftime('%d %b %H:%M', time.localtime(new[0]['started'])), '-', time.strftime('%H:%M', time.localtime(new[-1]['finished'])))
old = json.loads((Path(os.environ['LOCALAPPDATA']) / 'Temp/ticketsense_cache/llm_cache.json').read_text(encoding='utf-8'))
print('553 originals intact in the copy', all(cache[k] == v for k, v in old.items()), '| new answers', len(cache) - len(old), '| first 559 events intact', events[:559] == json.loads((Path(os.environ['LOCALAPPDATA']) / 'Temp/ticketsense_cache/inference_usage.json').read_text(encoding='utf-8'))['events'])
