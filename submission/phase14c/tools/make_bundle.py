"""Collect only the saved answers this notebook reads. usage: make_bundle.py NOTEBOOK OUTPUT_DIR
No usage record, key, log or unrelated answer is included. Do not share the result without permission."""
import json, subprocess, sys, tempfile
from pathlib import Path
here = Path(__file__).resolve().parents[1]; out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
nb = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
at = next(i for i, c in enumerate(nb['cells']) if c['id'] == 'sta-007')
cell = lambda cid, s: {'cell_type': 'code', 'id': cid, 'metadata': {}, 'outputs': [], 'execution_count': None, 'source': [s]}
nb['cells'].insert(at + 1, cell('watch', "_used, _read = [], _from_cache\ndef _from_cache(model, key, call_id):\n    _used.append(key); return _read(model, key, call_id)"))
nb['cells'].append(cell('used', "print(json.dumps(sorted(set(_used))))"))
with tempfile.TemporaryDirectory() as t:
    src, done = Path(t) / 'a.ipynb', Path(t) / 'b.ipynb'; src.write_text(json.dumps(nb), encoding='utf-8')
    subprocess.run([sys.executable, '-B', str(here / 'tools/run_notebook.py'), str(src), str(done)], check=True, stderr=subprocess.DEVNULL)
    keys = json.loads(json.loads(done.read_text(encoding='utf-8'))['cells'][-1]['outputs'][0]['text'])
full = json.loads((here / 'ticketsense_cache/llm_cache.json').read_text(encoding='utf-8'))
(out / 'llm_cache.json').write_text(json.dumps({k: full[k] for k in keys}, ensure_ascii=False), encoding='utf-8')
print('bundle:', len(keys), 'of', len(full), 'saved answers,', (out / 'llm_cache.json').stat().st_size, 'bytes')
