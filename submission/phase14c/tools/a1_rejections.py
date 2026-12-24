"""Which clause does frozen A1 reject in accurate replies? Scripted text only; no model, no AGENT_SET ticket."""
import contextlib, io, os, re, runpy
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[3])
with contextlib.redirect_stdout(io.StringIO()): g = runpy.run_path('docs/phase14b/checks/a1_contract.py')
a, R, n = g['a'], g['R'], 0
for act, intent, obs, reply in g['cases']:
    r = R(action=act, reply=reply, observations=[obs]); found = a['verify'](r, intent)
    if not found: continue
    n += 1
    print(f"R{n} {act}/{intent} order is {obs['status']} | {re.sub(chr(92)+'d', '#', reply)}\n   literal rules: {g['lit'](r, intent) or 'accept'} | grader wrong_facts: {g['m']['wrong_facts'](reply, obs['order_id']) or 'none'} | A1: {found}")
    for part in re.split(r";|\n+|(?<!\bRs)\.(?=\s+[a-z])|,\s*(?:and\s+)?(?=[a-z])|\s+and\s+", reply, flags=re.I):
        if part.strip(' .!'): print('     part:', re.sub(r'\d', '#', part.strip()), '->', a['verify'](R(action=act, reply=part.strip(), observations=[obs]), intent) or 'accepted')
print(n, 'rejected of', len(g['cases']))
