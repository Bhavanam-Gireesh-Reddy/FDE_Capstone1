"""Run a notebook top to bottom in a new kernel and an empty folder, and save it with its outputs.

usage: run_notebook.py SOURCE OUTPUT [--cache DIR] [--record FILE] [--real-listing]
Only the notebook and the saved answers are copied into the temporary folder. Two blocks apply: name lookup is refused,
and every HTTP request is refused before sending, except the notebook's own in-process API tests. The kernel gets a
placeholder key, and a local stand-in answers the setup model listing and says so in that cell's output.

--real-listing (needs separate approval) uses the private key, runs beside this folder, and lets exactly one request out:
GET /openai/v1/models at api.groq.com. Model calls stay refused.
"""
import argparse, hashlib, json, os, shutil, sys, tempfile, time
from pathlib import Path
from jupyter_client.manager import KernelManager

STARTUP = '''
def _guard():
    import os, socket, types
    import httpx, httpx2
    log, real, sent = os.environ.pop("RUN_LOG"), os.environ.pop("RUN_REAL_LISTING") == "1", []
    def note(text):
        with open(log, "a") as f: f.write(text + "\\n")
    def check(request):
        if request.url.host == "testserver":      # the notebook's own in-process API tests
            return
        listing = (request.method, request.url.scheme, request.url.host, request.url.path) == ("GET", "https", "api.groq.com", "/openai/v1/models")
        ok = real and listing and not sent
        note(("sent " if ok else "refused ") + request.method + " " + request.url.path)
        if not ok:
            raise RuntimeError("refused: network requests are blocked in this run")
        sent.append(1)
    def wrap(cls, is_async):
        original = cls.send
        if is_async:
            async def send(self, request, **kwargs):
                check(request); return await original(self, request, **kwargs)
        else:
            def send(self, request, **kwargs):
                check(request); return original(self, request, **kwargs)
        cls.send = send
    for lib in (httpx, httpx2):
        wrap(lib.Client, False); wrap(lib.AsyncClient, True)
    if not real:
        def denied(*args, **kwargs):
            note("refused name lookup"); raise OSError("name lookup is blocked in this run")
        socket.getaddrinfo = denied
        from openai.resources.models import Models
        def listing(self, **kwargs):
            print("[offline run] Groq was not contacted; a local stand-in answered the model listing.")
            return types.SimpleNamespace(data=[types.SimpleNamespace(id=i) for i in ("openai/gpt-oss-20b", "openai/gpt-oss-120b")])
        Models.list = listing
_guard(); del _guard
'''
if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('source'); a.add_argument('output'); a.add_argument('--cache')
    a.add_argument('--record'); a.add_argument('--startup'); a.add_argument('--keep-cache')   # the last two serve simulate_fresh.py
    a.add_argument('--real-listing', action='store_true'); a = a.parse_args()
    here = Path(__file__).resolve().parents[1]
    cache = Path(a.cache) if a.cache else here / 'ticketsense_cache'
    nb = json.loads(Path(a.source).read_text(encoding='utf-8'))
    with tempfile.TemporaryDirectory(prefix='ts_run_', ignore_cleanup_errors=True) as temp:
        temp = Path(temp); startup = temp / 'ipython/profile_default/startup'; startup.mkdir(parents=True)
        (startup / '00-guard.py').write_text(STARTUP, encoding='utf-8')
        if a.startup: shutil.copyfile(a.startup, startup / '01-extra.py')
        work = temp / 'work'; (work / 'ticketsense_cache').mkdir(parents=True)
        for f in cache.glob('*.json'): shutil.copyfile(f, work / 'ticketsense_cache' / f.name)
        before = {f.name: f.read_bytes() for f in (work / 'ticketsense_cache').glob('*.json')}
        log = temp / 'network.txt'; log.touch()
        env = {k: v for k, v in os.environ.items() if k not in ('TS_CACHE_DIR', 'GROQ_API_KEY')}
        env.update(IPYTHONDIR=str(temp / 'ipython'), RUN_LOG=str(log), RUN_REAL_LISTING='01'[a.real_listing], PYTHONUTF8='1',
                   PYTHONDONTWRITEBYTECODE='1', HF_HUB_OFFLINE='1', HF_DATASETS_OFFLINE='1', HF_DATASETS_DISABLE_PROGRESS_BARS='1')
        if not a.real_listing: env['GROQ_API_KEY'] = 'offline-placeholder'
        km = KernelManager(kernel_name='python3')
        km.kernel_spec.argv = [sys.executable, '-m', 'ipykernel_launcher', '-f', '{connection_file}']
        km.start_kernel(cwd=str(here if a.real_listing else work), env=env)
        kc = km.client(); kc.start_channels(); error = None; t0 = time.time(); ran = 0
        try:
            kc.wait_for_ready(timeout=60); t0 = time.time()
            for cell in nb['cells']:
                if cell['cell_type'] != 'code': continue
                outputs = []
                def hook(msg):
                    kind, body = msg['msg_type'], msg['content']
                    if kind == 'stream':
                        if outputs and outputs[-1].get('name') == body['name']: outputs[-1]['text'] += body['text']
                        else: outputs.append({'output_type': 'stream', 'name': body['name'], 'text': body['text']})
                    elif kind in ('execute_result', 'display_data'):
                        item = {'output_type': kind, 'data': body['data'], 'metadata': body['metadata']}
                        if kind == 'execute_result': item['execution_count'] = body['execution_count']
                        outputs.append(item)
                    elif kind == 'error':
                        outputs.append({'output_type': 'error', **{k: body[k] for k in ('ename', 'evalue', 'traceback')}})
                reply = kc.execute_interactive(''.join(cell['source']), timeout=100, output_hook=hook)['content']
                cell['outputs'], cell['execution_count'] = outputs, reply['execution_count']; ran += 1
                if reply['status'] != 'ok':
                    error = f"stopped at {cell['id']}: {reply['ename']}: {reply['evalue'][:160]}"; break
        finally:
            seconds = round(time.time() - t0, 1); kc.stop_channels(); km.shutdown_kernel(now=True)
        network = log.read_text().splitlines()
        same = all((work / 'ticketsense_cache' / k).read_bytes() == v for k, v in before.items())
        if a.keep_cache:
            for f in (work / 'ticketsense_cache').glob('*.json'): shutil.copyfile(f, Path(a.keep_cache) / f.name)
    Path(a.output).write_text(json.dumps(nb, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    record = {'result': error or 'all cells ran', 'code_cells_run': ran, 'seconds': seconds, 'finished': time.strftime('%Y-%m-%dT%H:%M:%S%z'),
              'network': network or 'nothing sent or refused', 'saved_answers_unchanged': same, 'real_model_listing': a.real_listing,
              'notebook_sha256': hashlib.sha256(Path(a.output).read_bytes()).hexdigest()}
    if a.record: Path(a.record).write_text(json.dumps(record, indent=1) + '\n', encoding='utf-8')
    print(record['result'], f"| {ran} cells, {seconds}s | network: {record['network']} | saved answers unchanged: {same}")
    sys.exit(1 if error else 0)
