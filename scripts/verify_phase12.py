"""Offline prefix, receipt and admission audit for the sealed 86-record checkpoint."""
import os
from pathlib import Path
if not __debug__:
    raise RuntimeError("Enable integrity checks")
import run_phase11d_paired as r
d=Path.home()/'AppData/Local'/'Temp/ticketsense_cache'
os.environ.update(TS_CACHE_DIR=str(d),HF_HUB_OFFLINE='1',HF_DATASETS_OFFLINE='1')
p=next(Path('~/.cache/huggingface/datasets/bitext___bitext-customer-support-llm-chatbot-training-dataset').expanduser().rglob('*train.arrow'))
ns=r.load_notebook(p,d,live=False)
rows,keys,hashes=r.verify(ns,d)
c=r.read_json(r.OUT)
s=r.snapshot(ns)
assert c['protected']==hashes and c['holdout_sha256']==r.HOLDOUT_SHA256 and c['ordered_keys_sha256']==r.digest(keys)
assert c['prompt']==r.VERSION and c['model']==r.MODEL
for k in ('cache_sha256','events_sha256','cache','ledger_events'):
 assert s[k]==c['batches'][-1]['after'][k],k
events=ns['_quota_load']()['events']
assert [a for pred in c['predictions'] for a in pred['events']]==events[439:]
for i,pred in enumerate(c['predictions']):
 v=ns['CACHE'][keys[i]]
 assert pred['ticket_id']==rows[i]['ticket_id'] and r.digest(v)==pred['cache_digest']
 parsed=ns['parse_label'](v['content'])
 assert pred['valid']==(parsed is not None)
 if parsed:
  assert parsed.intent==pred['intent'] and parsed.confidence==pred['confidence']
  assert pred['needs_human']==(parsed.intent=='OTHER' or parsed.confidence=='low')
 for field in ('prompt_tokens','completion_tokens'):
  assert pred[field]==v[field]==pred['events'][-1][field]
assert len(c['predictions'])==86 and len(events)==525 and len(ns['CACHE'])==519
assert all(k not in ns['CACHE'] for k in keys[86:])
files=[r.OUT,d/'llm_cache.json',d/'inference_usage.json',Path('TicketSense_Final.ipynb'),Path('main.py'),
       *Path('docs').glob('phase9*.md'),*Path('docs').glob('phase10*.md'),Path('docs/phase11_api_checkpoint.json'),
       *Path('.').rglob('ReferenceNotebookForTicketsense.ipynb')]
seal=dict(protected=hashes,files={f.name:r.path_sha(f) for f in files},prefix=r.digest(c['predictions']),
          events=r.digest(events),cache=r.digest(ns['CACHE']),holdout=r.HOLDOUT_SHA256,remaining_keys=r.digest(keys[86:]))
out=Path('docs/phase12_evidence.json')
assert r.path_sha(out) == "7ad18afdc2161ac957b0be6213b74d42b6250b92eaa3a9cc80a3e7f5f1d65565"
assert [row["ticket_id"] for row in rows] == [f"REV-{i:03d}" for i in range(1,121)]
assert r.digest(c["predictions"][:26]) == "abee3f394386b8e8da7d0797e85986635e2488e3142f71556f3311301ad35889"
assert seal==r.read_json(out)
print('Verified 86, cache 519, ledger 525, next', rows[86]['ticket_id'],r.plan(ns,rows[86:]))

