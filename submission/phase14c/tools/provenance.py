"""Prove where each re-filed B0 answer came from. Reads originals only; writes provenance.json (hashes and counts, no text)."""
import contextlib, hashlib, json, os, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]; ROOT = HERE.parents[1]; os.chdir(ROOT)
sys.path[:0] = [str(ROOT / 'docs/phase14b/checks')]
import common
from common import ns, CACHE, LARGE, SMALL, b0_key, run
sha = lambda t: hashlib.sha256(t.encode('utf-8')).hexdigest()
stamp = lambda t: time.strftime('%Y-%m-%dT%H:%M:%S%z', time.localtime(t))
ledger = json.loads((common.d / 'inference_usage.json').read_text(encoding='utf-8'))['events']
work = json.loads((HERE / 'ticketsense_cache/llm_cache.json').read_text(encoding='utf-8'))
doc = (ROOT / 'docs/phase9e_live_validation.md').read_text(encoding='utf-8')
assert len(CACHE) == 553 and len(ledger) == 559
for c in ('sta-029', 'sta-031', 'sta-034'): run(c)
for label, value in (('agent_rules', ns['AGENT_RULES']), ('first_step', ns['FIRST_STEP']), ('next_step', ns['NEXT_STEP']),
                     ('sta-031', common.cells['sta-031']), ('sta-034', common.cells['sta-034'])):
    assert f'| {label} | {sha(value)} |' in doc, label
print('B0 prompt and code hashes equal the values recorded on 19 December')

def walk(stage, ticket, rows):
    def call(messages, model, json_mode=True, max_tokens=800, call_id=None, use=None):
        assert (model, json_mode, max_tokens) == (LARGE, True, 1000)
        assert messages[0] == {'role': 'system', 'content': ns['AGENT_RULES']} and ticket['text'] in messages[1]['content']
        dest = ns['_cache_key'](model, messages, json_mode, max_tokens); source = b0_key(stage, ticket['ticket_id'], dest)
        hit = CACHE[source]
        rows.append({'stage': stage, 'ticket': ticket['ticket_id'], 'turn': sum(r['ticket'] == ticket['ticket_id'] and r['stage'] == stage for r in rows) + 1,
            'model': model, 'source_key': source, 'destination_key': dest, 'request_sha256': sha(json.dumps(messages, sort_keys=True, ensure_ascii=False)),
            'answer_sha256': sha(json.dumps(hit, sort_keys=True, ensure_ascii=False)), **{k: hit[k] for k in ('prompt_tokens', 'completion_tokens', 'latency_ms')}})
        return dict(hit)
    ns['reset_db'](); ns['run_agent'](ticket['text'], LARGE, call=call); ns['reset_db']()

rows, A = [], ns['AGENT_SET']
for t in A:
    if t['ticket_id'] in ('A01', 'A10', 'A16'): walk('demo', t, rows)
for t in A: walk('audit', t, rows)
large = [e for e in ledger if e['model'] == LARGE]
want = [(r['prompt_tokens'], r['completion_tokens']) for r in rows]
got = [(e.get('prompt_tokens'), e.get('completion_tokens')) for e in large]
starts = [i for i in range(len(got) - len(want) + 1) if got[i:i + len(want)] == want]
assert len(starts) == 1, starts
run_events = large[starts[0]:starts[0] + len(want)]
assert all(e['status'] == 'success' for e in run_events)
for r, e in zip(rows, run_events): r.update(ledger_event=e['id'], started=stamp(e['started']), finished=stamp(e['finished']))
print(f'{len(rows)} B0 answers match {len(run_events)} consecutive successful calls, token for token, {rows[0]["started"]} to {rows[-1]["finished"]}')
audit, seen, demo = [r for r in rows if r['stage'] == 'audit'], {}, []
for r in audit:
    assert seen.setdefault(r['destination_key'], r) is r, 'two audit turns share one request'
    old = CACHE.get(r['destination_key'])
    if old is None: r['result'] = 're-filed'; assert work[r['destination_key']] == CACHE[r['source_key']]
    else:
        assert old['content'] == CACHE[r['source_key']]['content']; r['result'] = 'existing entry kept (same text)'; assert work[r['destination_key']] == old
for r in rows:
    if r['stage'] == 'demo':
        twin = seen.get(r['destination_key'])
        r['result'] = 'not re-filed: ' + ('no audit turn has this request' if twin is None else 'the audit answer to the same request is used; text ' + ('identical' if CACHE[twin['source_key']]['content'] == CACHE[r['source_key']]['content'] else 'differs'))
        demo.append(r)
assert all(work[k] == v for k, v in CACHE.items()) and len(work) == 615
count = lambda rs: {x: sum(r['result'] == x for r in rs) for x in sorted({r['result'] for r in rs})}
print('audit', len(audit), count(audit)); print('demo', len(demo), count(demo))
used = {s: {k: sum(r[k] for r in rows if r['stage'] == s) for k in ('prompt_tokens', 'completion_tokens')} for s in ('demo', 'audit')}; print(used)

# A0: the first official version. Its answers already sit under ordinary request keys.
A0 = dict(ns)
folder = ROOT / 'experiments/phase13/architectures/A0'
with contextlib.redirect_stdout(open(os.devnull, 'w')):
    for f in ('sta-031.txt', 'sta-034.txt'): exec(compile((folder / f).read_text(encoding='utf-8'), f, 'exec'), A0)
a0, lost = [], []
def first(ticket):
    def call(messages, model, json_mode=True, max_tokens=800, call_id=None, use=None):
        k = ns['_cache_key'](model, messages, json_mode, max_tokens)
        if k not in CACHE: lost.append((ticket['ticket_id'], k)); raise ConnectionError('recorded connection failure')
        a0.append((ticket['ticket_id'], CACHE[k]['prompt_tokens'], CACHE[k]['completion_tokens'])); return dict(CACHE[k])
    return call
for t in A: ns['reset_db'](); A0['run_agent'](t['text'], LARGE, call=first(t))
ns['reset_db']()
failed = [i for i, e in enumerate(large) if e['status'] == 'APIConnectionError']
seq = [(e.get('prompt_tokens'), e.get('completion_tokens')) if e['status'] == 'success' else 'fail' for e in large]
demo = ('A01', 'A10', 'A16')      # live first; the audit then reused these saved answers
live = [x[1:] for i in demo for x in a0 if x[0] == i] + [x[1:] for x in a0 if x[0] < 'A06' and x[0] not in demo]
before, after = live, [x[1:] for x in a0 if x[0] > 'A06' and x[0] not in demo]; at = failed[0]
print('A0 answers', len(a0), sum(x[1] for x in a0), sum(x[2] for x in a0), '| missing', [x[0] for x in lost], '| failed calls', [stamp(large[i]['started']) for i in failed],
      '| consecutive', failed == list(range(at, at + 3)), '| demo and A02-A05 just before', seq[at - len(before):at] == before, '| A07-A32 just after', seq[at + 3:at + 3 + len(after)] == after)
assert len(lost) == 1
for m, n in ((SMALL, 'SMALL TEST'), (LARGE, 'LARGE TEST')):
    ks = [CACHE[ns['_cache_key'](m, ns['build_messages'](t['text'], 'v1-zero'), True, 800)] for t in ns['TEST']]
    ev = [e for e in ledger if e['model'] == m]; w = [(k['prompt_tokens'], k['completion_tokens']) for k in ks]; g = [(e.get('prompt_tokens'), e.get('completion_tokens')) for e in ev]
    s = [i for i in range(len(g) - 59) if g[i:i + 60] == w]; days = sorted({stamp(e['started'])[:10] for e in ev[s[0]:s[0] + 60]}) if s else 'order differs'
    print(n, 'answers', len(ks), 'matching consecutive calls', len(s), days)
(HERE / 'provenance.json').write_text(json.dumps({'note': 'Hashes, counts and times only. No customer text and no model text.', 'b0_calls': rows,
    'a0': {'answers': len(a0), 'lost_ticket': lost[0][0], 'lost_request_key': lost[0][1], 'failed_attempts': [stamp(large[i]['started']) for i in failed]}}, indent=1), encoding='utf-8')
print('A0 lost request', lost[0][1])
