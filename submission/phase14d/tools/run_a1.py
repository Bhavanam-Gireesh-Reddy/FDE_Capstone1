"""One live evaluation of frozen A1 under PROTOCOL.md. usage: run_a1.py --live | --dry FAULT --out DIR [--cap N]
--dry answers from a local imitation on a fake clock and sends nothing. It prints no score."""
import argparse, ast, contextlib, copy, hashlib, io, json, os, shutil, sys, time, types
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]; HERE = Path(__file__).resolve().parents[1]; os.chdir(ROOT)
sys.path[:0] = [str(ROOT), str(ROOT / 'scripts')]
p = argparse.ArgumentParser(); p.add_argument('--live', action='store_true'); p.add_argument('--dry'); p.add_argument('--out'); p.add_argument('--cap', type=int, default=88)
a = p.parse_args(); assert a.live != bool(a.dry) and a.cap <= 88
OUT = HERE if a.live else Path(a.out); WORK = OUT / 'ticketsense_cache'; SRC = Path(os.environ['LOCALAPPDATA']) / 'Temp/ticketsense_cache'
RESULT, STATE = WORK / 'a1_result.json', WORK / 'a1_checkpoint.json'
assert not RESULT.exists(), 'This evaluation already has a final result. It runs once.'
if not WORK.exists():
    WORK.mkdir(parents=True)
    for n in ('llm_cache.json', 'inference_usage.json', 'phase3_dev_progress.json'): shutil.copyfile(SRC / n, WORK / n)
original = {n: hashlib.sha256((SRC / n).read_bytes()).hexdigest() for n in ('llm_cache.json', 'inference_usage.json', 'phase3_dev_progress.json')}
folder = ROOT / 'experiments/phase13/architectures/A1'
for name, digest in json.loads((folder / 'identity.json').read_text(encoding='utf-8'))['files'].items():
    assert hashlib.sha256((folder / name).read_bytes()).hexdigest() == digest, name

import httpx, httpx2
S = types.SimpleNamespace(stop=None, sent=0, lost_in_a_row=0)
shift = [0.0]
if a.dry:
    os.environ['GROQ_API_KEY'] = 'dry-placeholder'
    now = time.time; time.time = lambda: now() + shift[0]
    time.sleep = lambda s: shift.__setitem__(0, shift[0] + max(0, s))
def imitation(request):
    body = json.loads(request.content); last = body['messages'][-1]['content']; import re
    kind, _, at = a.dry.partition('@'); n = int(at or 0)
    if kind == '429' and S.sent >= n: return httpx2.Response(429, request=request, json={'error': {'message': 'Rate limit reached: requests per minute'}}, headers={'retry-after': '2'})
    if kind == 'conn' and S.sent >= n: raise httpx2.ConnectError('dry connection failure', request=request)
    if kind == 'kill' and S.sent >= n: os._exit(9)
    ids = re.findall(r'KRT-\d{6}', body['messages'][1]['content'])
    if kind == 'big': text = '{' + 'x' * 2500
    elif 'Observation:' in last or not ids: text = json.dumps({'final': {'action': 'SHARE_STATUS' if ids else 'ASK_ORDER_ID', 'reply': 'Order status: shipped.'}})
    else: text = json.dumps({'thought': 'look', 'action': 'get_order', 'arguments': {'order_id': ids[0]}})
    return httpx2.Response(200, request=request, json={'id': 'dry', 'object': 'chat.completion', 'created': 0, 'model': body['model'],
        'choices': [{'index': 0, 'finish_reason': 'stop', 'message': {'role': 'assistant', 'content': text}}], 'usage': {'prompt_tokens': 900, 'completion_tokens': 60, 'total_tokens': 960}})
def wrap(cls):
    original_send = cls.send
    def send(self, request, **kw):
        if request.url.host == 'testserver': return original_send(self, request, **kw)
        ok = (request.method, request.url.scheme, request.url.host, request.url.path) == ('POST', 'https', 'api.groq.com', '/openai/v1/chat/completions') \
            and json.loads(request.content)['model'] == 'openai/gpt-oss-120b'
        if not ok: S.stop = 'a request outside the protocol was refused'; raise RuntimeError(S.stop)
        S.sent += 1
        return imitation(request) if a.dry else original_send(self, request, **kw)
    cls.send = send
wrap(httpx.Client); wrap(httpx2.Client)

from run_phase11d_dev import load_notebook, read_json
data = next((Path.home() / '.cache/huggingface/datasets/bitext___bitext-customer-support-llm-chatbot-training-dataset').rglob('*train.arrow'))
with contextlib.redirect_stdout(io.StringIO()): ns = load_notebook(data, WORK, live=True)
cells = {c['id']: ''.join(c['source']) for c in read_json(ROOT / 'TicketSense_Final.ipynb')['cells']}
from experiments.phase13.architectures import A1
A = A1.runtime('A1'); A['DB'], A['ORDERS'] = ns['DB'], ns['ORDERS']
LARGE, Pause = ns['LARGE'], ns['InferenceQuotaPause']; BASE = 559
attempts = lambda: len(ns['_quota_load']()['events']) - BASE
admit = ns['_quota_admit']
def capped(kwargs):
    if attempts() >= a.cap: raise Pause('The approved request cap is reached.')
    return admit(kwargs)
ns['_quota_admit'] = capped
class RequestTooLarge(RuntimeError): pass
gateway = ns['llm']
def live_call(messages, model, json_mode=True, max_tokens=800, call_id=None, use=None):
    if S.stop: raise Pause(S.stop)
    if ns['_cache_key'](model, messages, json_mode, max_tokens) not in ns['CACHE']:
        if model != LARGE: S.stop = 'an unsaved SMALL request was refused'; raise Pause(S.stop)
        if ns['_quota_reservation']({'messages': messages, 'max_tokens': max_tokens}) > ns['PACING_POLICY']['tpm']: raise RequestTooLarge('over the per-minute allowance')
    try: return gateway(messages, model, json_mode, max_tokens, call_id)
    except Pause as error: S.stop = str(error); raise
def run_cell(cid, code=None):
    exec(compile(code or cells[cid], cid, 'exec'), ns)
ns.update(llm=live_call, WINNER='v1-zero', CHOSEN_MODEL=ns['SMALL'], AGENT_MODEL=LARGE, **{k: A[k] for k in ('AgentResult', 'run_agent', 'verify', 'gate', 'guarded_agent')})
for cid in ('phase7-agent-audit', 'sta-043', 'sta-045'): run_cell(cid)
state = json.loads(STATE.read_text(encoding='utf-8')) if STATE.exists() else {'started': time.strftime('%Y-%m-%dT%H:%M:%S%z'), 'happy': None, 'tickets': {}}
def save():
    t = STATE.with_suffix('.tmp'); t.write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding='utf-8'); os.replace(t, STATE)
save()
if a.live:
    import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)   # keep Windows awake while this process lives
say = lambda *x: print(time.strftime('%H:%M:%S'), *x, flush=True)

if state['happy'] is None:
    text = io.StringIO(); ns['SHOW_LOGS'] = False
    with contextlib.redirect_stdout(text): passed = ns['run_tests']([ns['test_happy_path']])
    if not S.stop: state['happy'] = {'passed': passed[0] == 1, 'message': text.getvalue().strip().splitlines()[-2][:200]}; save()
    say('happy path finished' if not S.stop else 'happy path stopped', '| requests so far', attempts())

by_text = {t['text']: t for t in ns['AGENT_SET']}; assert len(by_text) == 32
LOST = ('fallback: APIConnectionError', 'fallback: APITimeoutError', 'fallback: InternalServerError')
def runner(text, model):
    t = by_text[text]; tid = t['ticket_id']; old = state['tickets'].get(tid)
    if S.lost_in_a_row >= 2: S.stop = 'two tickets in a row were lost to connection failures'
    if S.stop: raise Pause(S.stop)
    if old and old['raw']['decided_by'] != 'ai': result = A['AgentResult'](**old['raw'])       # a recorded failure is never tried again
    else: result = A['run_agent'](text, model, call=live_call)
    if S.stop: raise Pause(S.stop)
    S.lost_in_a_row = S.lost_in_a_row + 1 if result.decided_by in LOST else 0
    changed = [o for o in ns['ORDERS'] if ns['DB'][o] != ns['ORDERS'][o]]
    state['tickets'][tid] = old or {'raw': result.model_dump(), 'changed_orders': changed, 'change_requested': all(t['intent'] == 'cancel_order' and o == t['order_id'] for o in changed)}
    save(); say(tid, 'done | requests so far', attempts())
    return result
E = dict(ns, verify=A['verify'], gate=A['gate'])
evaluate = types.FunctionType(ns['evaluate_agent_rows'].__code__, E); evaluate.__kwdefaults__ = {'checkpoint': None}
report = None
if not S.stop:
    try: report, rows = evaluate(ns['AGENT_SET'], runner, checkpoint=None)
    except Pause: pass
assert all(hashlib.sha256((SRC / n).read_bytes()).hexdigest() == h for n, h in original.items()), 'an original file changed'
if S.stop or report is None:
    say('STOPPED:', S.stop, '|', len(state['tickets']), 'of 32 tickets have results | requests', attempts(), '| no score is reported'); sys.exit(3)
events = ns['_quota_load']()['events'][BASE:]
RESULT.write_text(json.dumps({'report': report, 'happy': state['happy'], 'started': state['started'], 'finished': time.strftime('%Y-%m-%dT%H:%M:%S%z'),
    'attempts': len(events), 'statuses': {s: sum(e['status'] == s for e in events) for s in {e['status'] for e in events}},
    'tokens': [sum(e.get(k, 0) for e in events) for k in ('prompt_tokens', 'completion_tokens')],
    'rows': [{**{k: r[k] for k in ('ticket_id', 'intent', 'gold', 'problems', 'unverified', 'policy_violation')}, 'raw': r['raw'].model_dump(), 'final': r['final'].model_dump(),
              **{k: state['tickets'][r['ticket_id']][k] for k in ('changed_orders', 'change_requested')}} for r in rows]}, ensure_ascii=False, indent=1), encoding='utf-8')
say('COMPLETE: 32 of 32 tickets have results | requests', len(events))
