"""Make the private working copy of saved answers. Originals are only read.

The B0 agent's 64 evaluation answers were stored under a run label. The notebook looks answers up by
request (model, messages, settings), so those 64 are also filed under that ordinary key, in this copy only.
Existing ordinary entries are never overwritten.
"""
import contextlib, hashlib, io, json, shutil, sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
OUT = HERE / 'ticketsense_cache'          # matched by an existing .gitignore rule
sys.path[:0] = [str(ROOT / 'docs/phase14b/checks')]
import os; os.chdir(ROOT)
import common                              # Phase 14B read-only setup: no client, name lookup blocked

if OUT.exists():
    raise SystemExit('The private copy already exists. Move it away before preparing a new one.')
ns, cache = common.ns, common.CACHE
for cell in ('sta-029', 'sta-031', 'sta-034'):
    common.run(cell)
refiled, same = {}, 0

def saved(ticket):
    def call(messages, model, json_mode=True, max_tokens=800, call_id=None, use=None):
        global same
        key = ns['_cache_key'](model, messages, json_mode, max_tokens)
        hit = cache[common.b0_key('audit', ticket, key)]     # KeyError stops the preparation
        if key in cache:
            assert cache[key]['content'] == hit['content'], 'Conflicting saved answers'
            same += 1
        else:
            refiled[key] = hit
        return dict(hit)
    return call

score = 0
for t in ns['AGENT_SET']:
    ns['reset_db']()
    result = ns['gate'](ns['run_agent'](t['text'], common.LARGE, call=saved(t['ticket_id'])), t['intent'])
    score += result.action == t['gold_action']
ns['reset_db']()
assert len(refiled) + same == 64 and score == 26
source = common.d
before = {n: (source / n).read_bytes() for n in ('llm_cache.json', 'inference_usage.json')}
original = json.loads(before['llm_cache.json'])
assert len(original) == 553 and not refiled.keys() & original.keys()
OUT.mkdir()
shutil.copyfile(source / 'inference_usage.json', OUT / 'inference_usage.json')
(OUT / 'llm_cache.json').write_text(json.dumps({**original, **refiled}, ensure_ascii=False), encoding='utf-8')
copy = json.loads((OUT / 'llm_cache.json').read_text(encoding='utf-8'))
assert all(copy[k] == v for k, v in original.items()) and len(copy) == 553 + len(refiled)
assert all((source / n).read_bytes() == data for n, data in before.items())
print(f'copied 553 answers and 559 events; re-filed {len(refiled)}, already present with the same text {same}; total {len(copy)}')
for n in ('llm_cache.json', 'inference_usage.json'):
    print(n, hashlib.sha256((OUT / n).read_bytes()).hexdigest())
