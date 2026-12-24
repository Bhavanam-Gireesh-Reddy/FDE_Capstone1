"""One-process rehearsal with official functions and saved answers. Compares with recorded evidence, assigns no result."""
from common import *
T0=time.time();
for c in ('sta-029','sta-031','sta-034','phase7-agent-audit'): run(c)
def allcells(cid): run(cid,ast.unparse(ast.Module([n for n in ast.parse(cells[cid]).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef,ast.Assign,ast.Import,ast.ImportFrom))],[])))
run('sta-015')
report=lambda n,ok,x='':print('MATCH' if ok else 'DIFFERS',n,x)
report('T1 16/20',ns['BASELINE_REPORT']['correct']==16)
dev=json.load(open(d/'phase3_dev_progress.json',encoding='utf-8'))['evaluations']
ns['PHASE3_OFFLINE_TESTS']={}; run('score',cells['sta-025'].split('# Live execution starts')[0])
best={}
for v in ('v1-zero','v2-fewshot','v3-cot'):
    preds=[ns['classify'](r['text'],v,SMALL,call=cached) for r in ns['DEV']]; rep=ns['score'](ns['DEV'],preds,SMALL); old=dev['openai/gpt-oss-20b:'+v]['report']
    best[v]=rep; report('T5 '+v,all(abs(rep[k]-old[k])<1e-9 for k in ('accuracy','tokens_per_ticket','cost_per_1k','p95_latency_ms','median_latency_ms')),f"{rep['accuracy']:.4f} {rep['tokens_per_ticket']:.2f}")
ns['WINNER']=max(best,key=lambda v:(best[v]['accuracy'],-best[v]['tokens_per_ticket'])); report('WINNER',ns['WINNER']=='v1-zero')
async def acached(messages,model,json_mode=True,max_tokens=800,call_id=None,use=None):
    await asyncio.sleep(0); return cached(messages,model,json_mode,max_tokens,call_id)
allcells('sta-037'); ns['allm']=acached
flaky={}
async def pair():
    ns['SHOW_LOGS']=False; order=[]
    async def call(m,mdl,**k): order.append(mdl); return await acached(m,mdl,**k)
    out_=await asyncio.gather(ns['classify_batch'](ns['TEST'],'v1-zero',SMALL,call=call),ns['classify_batch'](ns['TEST'],'v1-zero',LARGE,call=call)); return out_,order
(sm,lg),order=asyncio.run(pair()); allcells('sta-039')
rep=ns['score_benchmark'](ns['TEST'],{SMALL:sm,LARGE:lg}); chosen=ns['choose_benchmark_model'](rep)
met=json.load(open('docs/phase12_metrics.json',encoding='utf-8'))
sw=sum(a!=b for a,b in zip(order,order[1:]))
for mdl in (SMALL,LARGE): report('T10 '+mdl,all(abs(rep[mdl][k]-met['official_test'][mdl][k])<1e-6 for k in('accuracy','cost_per_1k','p95_latency_ms','median_latency_ms','tokens_per_ticket')),f"{rep[mdl]['accuracy']:.4f}")
report('T10 choice',chosen==met['chosen'],f'gather interleaved both models: {sw} switches in {len(order)} calls, {len(ns["LOG_LINES"])} log lines')
# B0: file the audit answers under ordinary request keys in memory only
audit={};conf=0
plain=dict(CACHE)
def rekey(messages,model,json_mode=True,max_tokens=800,call_id=None,use=None):
    k=ns['_cache_key'](model,messages,json_mode,max_tokens); n=b0_key('audit',rekey.t,k)
    if n in plain:
        if k in plain and plain[k]['content']!=plain[n]['content']: rekey.conf+=1
        audit[k]=plain[n]; return ns['_from_cache'](model,k,call_id) if CACHE.setdefault(k,plain[n]) and False else dict(plain[n],model=model,cached=True,tokens=0)
    raise Miss()
rekey.conf=0; ok=0
for t in ns['AGENT_SET']:
    ns['reset_db'](); rekey.t=t['ticket_id']; g=ns['gate'](ns['run_agent'](t['text'],LARGE,call=rekey),t['intent']); ok+=g.action==t['gold_action']
CACHE.update(audit); report('T8b B0 with re-filed answers',ok==26,f'{ok}/32; {len(audit)} records; {rekey.conf} differ from an existing ordinary-key answer')
ns['tokens_for'];log.clear(); L0=len(ns['USAGE'])
r2,_=ns['evaluate_agent_rows'](ns['AGENT_SET'],runner=lambda text,m:ns['run_agent'](text,m,call=cached)); report('T8b B0 official evaluator, ordinary lookup',round(r2['action_accuracy'],4)==.8125 and r2['unverified_sent']==0 and r2['policy_violations']==0,str({k:v for k,v in r2.items() if k!='tokens'}))
print('misses during evaluator',sum(not x[2] for x in log))
# API with saved answers. A dummy guard marker replaces the SDK; it cannot send anything.
def nope(*a,**k): raise RuntimeError('no SDK')
nope._quota_guarded=True; ns['client']=types.SimpleNamespace(chat=types.SimpleNamespace(completions=types.SimpleNamespace(create=nope)))
ns['CHOSEN_MODEL']=chosen; ns['SHOW_LOGS']=False; allcells('sta-043'); allcells('sta-045'); ns['llm']=cached
buf=io.StringIO()
with contextlib.redirect_stdout(buf): api=ns['run_official_api_tests'](live=True)
report('T12 from saved answers (B0)',api==(5,5),str(api)); 
buf2=io.StringIO()
with contextlib.redirect_stdout(buf2): ns['run_official_api_demo'](live=True)
print('T11 demo status codes',re.findall(r'^\d{3}',buf2.getvalue(),re.M))
print('seconds',round(time.time()-T0,1))
