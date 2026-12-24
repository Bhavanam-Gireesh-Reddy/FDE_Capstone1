"""B0 against the literal Task 7b and 8a wording, using saved answers and scripted replies. Diagnosis only: no score is replaced."""
import contextlib, io, json, os, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]; os.chdir(ROOT); sys.path[:0] = [str(ROOT / 'docs/phase14b/checks')]
from common import ns, LARGE, run
for c in ('sta-029', 'sta-031', 'sta-034'): run(c)
text = (ROOT / 'docs/phase14b/checks/a1_contract.py').read_text(encoding='utf-8')
saved = json.loads((ROOT / 'submission/phase14c/ticketsense_cache/llm_cache.json').read_text(encoding='utf-8'))
# Part 1: the same scripted Task 7b checks that A1 received, pointed at B0.
part = text.replace("a=A1.runtime('A1')", "a=B0").split('# 1) everything the literal check rejects')[0]
g = {'B0': ns, '__name__': 'b0'}; buf = io.StringIO()
with contextlib.redirect_stdout(buf): exec(compile(part, 'contract', 'exec'), g)
lines = [l for l in buf.getvalue().splitlines() if l[:4] in ('PASS', 'DIFF') and ' 7b' in l]
print('Task 7b:', sum(l.startswith('PASS') for l in lines), 'match'); print(*[l for l in lines if l.startswith('DIFF')], sep='\n')
# Part 2: what the gate did to each of the 32 saved raw results.
lit, n = g['lit'], dict(right=0, own=0, course=0, unflagged=0, unflagged_changed=0, unflagged_wording=0, flagged=0, flagged_sent=0, course_flags=0)
def call(messages, model, json_mode=True, max_tokens=800, call_id=None): return dict(saved[ns['_cache_key'](model, messages, json_mode, max_tokens)])
for t in ns['AGENT_SET']:
    ns['reset_db'](); raw = ns['run_agent'](t['text'], LARGE, call=call); final = ns['gate'](raw, t['intent']); gold = t['gold_action']
    own, course = ns['verify'](raw, t['intent']), lit(raw, t['intent'])
    n['right'] += final.action == gold
    n['own'] += ('ESCALATE' if own else raw.action) == gold; n['course'] += ('ESCALATE' if course else raw.action) == gold
    n['course_flags'] += bool(course)
    if own: n['flagged'] += 1; n['flagged_sent'] += final.action != 'ESCALATE'
    else: n['unflagged'] += 1; n['unflagged_changed'] += final is not raw; n['unflagged_wording'] += (final.reply, final.action) != (raw.reply, raw.action)
    if course: print('  course rules flag', t['ticket_id'], course)
ns['reset_db'](); print(n)
