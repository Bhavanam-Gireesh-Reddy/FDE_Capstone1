"""Check an executed notebook against the recorded evidence and the course file. usage: check_notebook.py NOTEBOOK [REPEAT]"""
import hashlib, json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]; ROOT = HERE.parents[1]
load = lambda p: json.loads(Path(p).read_text(encoding='utf-8'))
nb, ref, rec = load(sys.argv[1]), load(ROOT / 'ReferenceNotebookForTicketsense.ipynb'), load(ROOT / 'docs/phase12_metrics.json')
S = lambda c: ''.join(c['source'])
code = [c for c in nb['cells'] if c['cell_type'] == 'code']
out = {c['id']: ''.join(o.get('text', '') for o in c['outputs']) for c in code}
bad = []
def check(name, ok, note=''):
    print('PASS' if ok else 'FAIL', name, note); bad.extend([] if ok else [name])
check('every code cell ran in order', [c['execution_count'] for c in code] == list(range(1, len(code) + 1)), len(code))
check('no errors or warnings in outputs', all(o['output_type'] == 'stream' and o['name'] == 'stdout' for c in code for o in c['outputs']))
ours = {c['id']: S(c) for c in nb['cells']}
work = [c for c in ref['cells'] if c['cell_type'] == 'code' and 'YOUR CODE HERE' in S(c)]
answers = [c for c in ref['cells'] if c['cell_type'] == 'markdown' and S(c).startswith('**✍️')]
ids = lambda cs: {c['id'] if 'id' in c else None for c in cs}
position = {S(c): f'sta-{i:03d}' for i, c in enumerate(ref['cells'])}
given = [c for c in ref['cells'] if c not in work and c not in answers]
check('provided course cells unchanged', all(ours.get(position[S(c)]) == S(c) for c in given), len(given))
check('all task cells filled in', all('YOUR CODE HERE' not in ours[position[S(c)]] for c in work), len(work))
check('three written answers present', len(answers) == 3 and all(ours[position[S(c)]] != S(c) for c in answers))
check('results are not typed in', not any(re.search(r'^\s*(TEST_RESULTS|AGENT_REPORT\w*|API_TESTS|DEV_RESULTS|WINNER|CHOSEN_MODEL)\s*=\s*[\'"{(\[\d]', S(c), re.M) for c in code))
check('baseline 16/20', 'accuracy: 0.800 (16/20)' in out['sta-015'])
rows = {l.split()[0]: l.split() for l in out['sta-025'].splitlines() if l.startswith(('v1-', 'v2-', 'v3-'))}
check('DEV table and winner', [rows[v][2] for v in rows] == ['0.933'] * 3 and [rows[v][7] for v in rows] == ['476.5', '694.5', '518.9'] and 'WINNER = v1-zero' in out['sta-025'])
check('agent demo shows three tickets', all(re.search(rf'^{t}  final=', out['task7-demo'], re.M) for t in ('A01', 'A10', 'A16')))
check('agent table has 32 rows', len(re.findall(r'^A\d\d ', out['task8-run'], re.M)) == 32)
old = rec['remediation_same_set']; agent = eval(re.search(r'^\{.*\}$', out['task8-run'], re.M)[0], {'__builtins__': {}})
check('agent report equals record', all(agent[k] == old[k] for k in old if k != 'tokens'), f"{agent['action_accuracy']*32:.0f}/32; tokens {agent['tokens']['tokens']} vs {old['tokens']['tokens']} (explained in README)")
table = [l.split()[:5] for l in out['task8-run'].splitlines() if re.match(r'A\d\d ', l)]
flagged = [l for l in out['task8-run'].splitlines() if re.match(r'A\d\d ', l) and len(l.split()) > 5]
miss = [r for r in table if r[2] != r[4]]
check('note: 6 misses all sent to a human', len(miss) == 6 and all(r[4] == 'ESCALATE' for r in miss))
check('note: 18 flagged, 16 with the right action', len(flagged) == 18 and sum(l.split()[2] == l.split()[3] for l in flagged) == 16)
check('gate departure is shown', 'flagged: 18; of these rebuilt and sent instead of escalated: 18' in out['task8-gate'] and 'escalated: 8/32' in out['task8-gate'], out['task8-gate'].splitlines()[1])
a0 = eval(re.search(r'^\{.*\}$', out['a0-run'], re.M)[0], {'__builtins__': {}}); first = rec['original']
check('A0 report equals record', all(a0[k] == first[k] for k in first if k != 'tokens'), f"{a0['action_accuracy']*32:.0f}/32; {a0['tokens']}")
check('A0 table: 32 rows, A06 lost to connection error', len(re.findall(r'^A\d\d ', out['a0-run'], re.M)) == 32 and re.search(r'^A06 .*APIConnectionError', out['a0-run'], re.M))
source = {f: (ROOT / f'experiments/phase13/architectures/A0/{f}.txt').read_text(encoding='utf-8').strip('\n') for f in ('sta-031', 'sta-034')}
check('A0 code is the frozen text', all(x in ours['a0-code'] for x in source.values()))
check('retry demo: 3 attempts each', out['phase8-official-task9-demo'].splitlines()[0].count('"attempts": 3') == 1 and out['phase8-official-task9-demo'].splitlines()[1].count('"attempts": 3') == 1)
for m, r in rec['official_test'].items():
    line = next(l.split() for l in out['task10-run'].splitlines() if l.startswith(m + ' '))
    want = [f"{r['accuracy']:.3f}", f"{r['invalid_rate']:.3f}", f"{r['median_latency_ms']:,.1f}", f"{r['p95_latency_ms']:,.1f}", str(r['prompt_tokens']), str(r['completion_tokens'])]
    check(f'TEST row equals record: {m}', line[1:7] == want and line[8] == f"{r['cost_per_1k']:.3f}", line[1:])
check('TEST: three log lines, chosen model', out['task10-run'].count('"ticket_id": "TEST-0') == 3 and 'CHOSEN_MODEL = ' + rec['chosen'] in out['task10-run'])
check('API demo: two 200 answers', len(re.findall(r'^200 ', out['task11-demo'], re.M)) == 2)
check('API tests 5/5', '5/5 tests passed' in out['task12-run'] and out['task12-run'].count('PASS  test_') == 5)
check('summary: one red line', out['sta-048'].count('❌') == 1 and out['sta-048'].count('✅') == 5)
check('zero new model calls', 'new model calls in this run: 0' in out['replay-usage'] and out['sta-048'].count(' 0 live calls') == 2)
used = [x for x in re.findall(r'([\d,]+) original tokens', out['replay-usage'])]
check('closing note token figures match the run', len(used) == 2 and all(u in ours['sta-049'] for u in used), used)
a1 = load(ROOT / 'submission/phase14d/ticketsense_cache/a1_result.json'); R = a1['rows']; note = ' '.join(ours['task8-note'].split())
right = [r for r in R if r['raw']['action'] == r['gold']]; got = sum(r['final']['action'] == r['gold'] for r in R)
check('A1 note matches the A1 run', len(R) == 32 and f'scored {got}/32 ({got / 32:.1%}) and failed the happy-path' in note and not a1['happy']['passed'] and f'right action on {len(right)} tickets' in note
      and f"blocked {sum(r['final']['action'] != r['gold'] for r in right)} of those" in note and 'I chose the version above after seeing both scores' in note, f'{got}/32')
text = json.dumps(nb, ensure_ascii=False)
check('no key, email or user path', not re.search(r'gsk_\w{8}|[\w.]+@gmail|Users[\\/]+\w+', text))
if len(sys.argv) > 2:
    clean = lambda t: re.sub(r'"?duration_ms"?: [\d.]+|\b[0-9a-f]{8}\b|wall time.*', '~', t)
    two = {c['id']: ''.join(o.get('text', '') for o in c['outputs']) for c in load(sys.argv[2])['cells'] if c['cell_type'] == 'code'}
    # The retry demo runs two tickets at once with random waits, so only the order of its log lines may differ.
    logs = lambda t: sorted(clean(l) for l in t.splitlines() if l.startswith('{'))
    same = lambda k: logs(out[k]) == logs(two[k]) if k == 'phase8-official-task9-demo' else clean(out[k]) == clean(two[k])
    diff = [k for k in out if not same(k)]
    check('a second run gives the same outputs', not diff, diff)
print('ALL CHECKS PASS' if not bad else f'FAILED: {bad}'); sys.exit(bool(bad))
