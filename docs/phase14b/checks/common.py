"""Phase 14B shared setup. Read-only: saved answers only, no SDK client, DNS denied, nothing written."""
import sys, os, json, socket, contextlib, io, collections, ast, copy, statistics as st
from pathlib import Path
ROOT=Path.cwd(); sys.path[:0]=[str(ROOT),str(ROOT/'scripts')]
def deny(*a,**k): raise RuntimeError('network denied')
# asyncio needs a local socket pair, so only name lookup is blocked. No client object exists.
socket.getaddrinfo=deny
from run_phase11d_dev import load_notebook, read_json
d=Path(os.environ['LOCALAPPDATA'])/'Temp/ticketsense_cache'
os.environ.update(TS_CACHE_DIR=str(d))
src=next((Path.home()/'.cache/huggingface/datasets/bitext___bitext-customer-support-llm-chatbot-training-dataset').rglob('*train.arrow'))
ns=load_notebook(src,d,live=False)
cells={c['id']:''.join(c['source']) for c in read_json(ROOT/'TicketSense_Final.ipynb')['cells']}
def run(cid,code=None):
    with contextlib.redirect_stdout(io.StringIO()): exec(compile(code or cells[cid],cid,'exec'),ns)
CACHE=ns['CACHE']; SMALL,LARGE=ns['SMALL'],ns['LARGE']
class Miss(Exception): pass
log=[]
def cached(messages,model,json_mode=True,max_tokens=800,call_id=None,use=None):
    k=ns['_cache_key'](model,messages,json_mode,max_tokens); hit=k in CACHE
    log.append((model,k,hit,ns['_quota_reservation'](dict(messages=messages,max_tokens=max_tokens)),call_id))
    if not hit: raise Miss()
    return ns['_from_cache'](model,k,call_id)
ns['llm']=cached
out={}
def section(name,f):
    log.clear(); r=f(); 
    out[name]=dict(calls=len(log),hits=sum(x[2] for x in log),miss=sum(not x[2] for x in log),
        keys=len({x[1] for x in log}),reserve_max=max(x[3] for x in log),reserve_sum=sum(x[3] for x in log),
        tokens=sum(CACHE[x[1]]['prompt_tokens']+CACHE[x[1]]['completion_tokens'] for x in log if x[2]))
    print(name,out[name],r if r is not None else ''); return list(log)
import hashlib, re, asyncio, types, time
NAMESPACE='phase9e-7eb6e21302da45c0a8c89585196dd901'   # published in docs/phase9e_live_validation.md
def b0_key(stage,ticket,key): return hashlib.sha256(f'{NAMESPACE}:{stage}:{ticket}:{key}'.encode()).hexdigest()
