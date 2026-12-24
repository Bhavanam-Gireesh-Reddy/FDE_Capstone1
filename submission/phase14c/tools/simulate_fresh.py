"""Simulate a first run WITHOUT historical files, one 'day' at a time. SIMULATION ONLY: nothing is sent.

A local imitation of Groq answers from the saved file, and waiting is done on a fake clock. It shows how the notebook behaves
in live mode under the notebook's own limits. It says nothing about the scores a real fresh run would get.
"""
import collections, json, os, subprocess, sys, tempfile
from pathlib import Path
here = Path(__file__).resolve().parents[1]
EXTRA = '''
def _simulate():
    import asyncio, hashlib, json, os, time, httpx, httpx2
    saved = json.load(open(os.environ["SIM_ANSWERS"], encoding="utf-8")); shift = [float(os.environ["SIM_SHIFT"])]
    now, nap = time.time, asyncio.sleep
    def sleep(seconds): shift[0] += max(0, seconds)
    async def asleep(seconds, result=None):
        shift[0] += max(0, seconds); await nap(0); return result
    time.time = lambda: now() + shift[0]; time.sleep = sleep
    def answer(lib, request):
        b = json.loads(request.content)
        blob = json.dumps({"model": b["model"], "messages": b["messages"], "json_mode": "response_format" in b, "max_tokens": b["max_tokens"],
                           "temperature": 0, "reasoning_effort": "low"}, sort_keys=True, ensure_ascii=False)
        hit = saved[hashlib.sha256(blob.encode("utf8")).hexdigest()]; p, c = hit["prompt_tokens"], hit["completion_tokens"]
        return lib.Response(200, request=request, json={"id": "sim", "object": "chat.completion", "created": 0, "model": b["model"],
            "choices": [{"index": 0, "finish_reason": "stop", "message": {"role": "assistant", "content": hit["content"]}}],
            "usage": {"prompt_tokens": p, "completion_tokens": c, "total_tokens": p + c}})
    def wrap(lib, cls, is_async):
        guarded = cls.send
        if is_async:
            async def send(self, request, **kw):
                return answer(lib, request) if request.url.host == "api.groq.com" else await guarded(self, request, **kw)
        else:
            def send(self, request, **kw):
                return answer(lib, request) if request.url.host == "api.groq.com" else guarded(self, request, **kw)
        cls.send = send
    for lib in (httpx, httpx2): wrap(lib, lib.Client, False); wrap(lib, lib.AsyncClient, True)
    import builtins; builtins._sim_asleep = asleep
_simulate(); del _simulate
'''
nb = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
for c in nb['cells']:
    s = ''.join(c['source'])
    if c['id'] == 'phase2-local-bootstrap': s = s.replace('ALLOW_LIVE_CALLS = False   #', 'ALLOW_LIVE_CALLS = True   #')
    if c['id'] in ('sta-037', 'phase2-quota-guard', 'sta-007'): s = s.replace('asyncio.sleep(', '_sim_asleep(')
    c['source'] = [s]
with tempfile.TemporaryDirectory() as t:
    t = Path(t); (t / 'n.ipynb').write_text(json.dumps(nb), encoding='utf-8'); (t / 'x.py').write_text(EXTRA, encoding='utf-8'); keep = t / 'cache'; keep.mkdir()
    env = dict(os.environ, SIM_ANSWERS=str(here / 'ticketsense_cache/llm_cache.json'))
    for day in range(1, 6):
        seen = len(json.loads((keep / 'inference_usage.json').read_text())['events']) if (keep / 'inference_usage.json').exists() else 0
        p = subprocess.run([sys.executable, '-B', str(here / 'tools/run_notebook.py'), str(t / 'n.ipynb'), str(t / 'o.ipynb'), '--cache', str(keep), '--keep-cache', str(keep),
                            '--startup', str(t / 'x.py')], env={**env, 'SIM_SHIFT': str((day - 1) * 100000)}, capture_output=True, text=True, encoding='utf-8')
        ev = json.loads((keep / 'inference_usage.json').read_text())['events'][seen:]
        print(f'day {day}:', p.stdout.strip().splitlines()[-1][:230] if p.stdout else p.stderr[-300:], '| simulated requests', dict(collections.Counter(e['model'][-4:] for e in ev)),
              f"| paced minutes {(max(e['started'] for e in ev) - min(e['started'] for e in ev)) / 60:.0f}" if ev else '', flush=True)
        if p.returncode == 0: break
    out = {c['id']: ''.join(o.get('text', '') for o in c.get('outputs', [])) for c in json.loads((t / 'o.ipynb').read_text(encoding='utf-8'))['cells'] if c['cell_type'] == 'code'}
    print(out['a0-run'][:90]); print(out['sta-048'][:900])
