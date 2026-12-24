"""A1 request sizing, pacing and cost. Saved reply texts act only as length stand-ins. No A1 action is recorded or scored."""
from common import *
import numpy as np
for c in ('sta-029','sta-031','sta-034'): run(c)
from experiments.phase13.architectures import runtime as hist, A1
a0,a1=hist('A0'),A1.runtime('A1')
for a in (a0,a1): a['ORDERS']=ns['ORDERS']
reserve=lambda m:ns['_quota_reservation'](dict(messages=m,max_tokens=1000)); size=lambda m:sum(len(x['content'].encode()) for x in m)
seen=[]
def saved(ticket,tape):
    def call(m,model,max_tokens=800,call_id=None,**k):
        key=ns['_cache_key'](model,m,True,max_tokens); h=CACHE.get(b0_key('audit',ticket,key)) or CACHE.get(key)
        if h is None: raise Miss()
        seen.append((size(m),len(m),h['prompt_tokens'],h['completion_tokens'])); tape.append(h['content']); return dict(h)
    return call
def fresh(a): ns['reset_db'](); a['DB']=ns['DB']
tapes={}
for a in (a0,ns):
    for t in ns['AGENT_SET']: fresh(a); tapes[t['ticket_id']]=[]; a['run_agent'](t['text'],LARGE,call=saved(t['ticket_id'],tapes[t['ticket_id']]))
agent=len(seen)
for r in ns['TEST']:
    m=ns['build_messages'](r['text'],'v1-zero'); h=CACHE[ns['_cache_key'](LARGE,m,True,800)]; seen.append((size(m),len(m),h['prompt_tokens'],h['completion_tokens']))
X=np.array([[b,n,1] for b,n,_,_ in seen],float); co,*_=np.linalg.lstsq(X,np.array([s[2] for s in seen],float),rcond=None)
done=st.mean(s[3] for s in seen[:agent]); print('token fit on',len(seen),'saved calls, max error',round(float(abs(X@co-[s[2] for s in seen]).max())),'tokens; mean completion',round(done))
def shape(text,tape):
    fresh(a1); it,rec=iter(tape),[]
    def call(m,model,**k):
        rec.append((reserve(m),size(m),len(m)))
        try: return dict(content=next(it))
        except StopIteration: raise Miss()
    a1['run_agent'](text,LARGE,call=call); return rec[:len(tape)]
rows={t['ticket_id']:shape(t['text'],tapes[t['ticket_id']]) for t in ns['AGENT_SET']}
ship=next(o for o in ns['ORDER_IDS'] if ns['ORDERS'][o]['status']=='shipped')
happy=shape(f'Where is my order {ship}? Please track it.',[json.dumps(dict(thought='Look up the order.',action='get_order',arguments=dict(order_id=ship))),'x'])
def cost(z):
    p=sum(float(co@[b,n,1]) for _,b,n in z); c=done*len(z); return round(p+c),round((p*.33+c*.71)/1e6,4)
def minutes(res):       # local guard: 7,000 reserved tokens / 60.1 s, 8 requests / 60.1 s, 7.5 s spacing
    t,h=0.,[]
    for r in res:
        if h: t=max(t,h[-1][0]+7.5)
        while True:
            w=[x for x in h if t-x[0]<60.1-1e-6]
            if len(w)<8 and sum(x[1] for x in w)+r<=7000: break
            t=w[0][0]+60.1
        h.append((t,r))
    return round(t/60,1)
audit=[x for r in rows.values() for x in r]; demo=[x for i in ('A01','A10','A16') for x in rows[i]]
for name,z in (('audit 32',audit),('happy path',happy),('SHARED CACHE: audit + happy',audit+happy),('NO REUSE: demo + audit + API A01 + happy',demo+audit+rows['A01']+happy)):
    print(name,'| turns',len(z),'| reservation max',max(x[0] for x in z),'sum',sum(x[0] for x in z),'| est tokens, USD',*cost(z),'| paced minutes',minutes([x[0] for x in z]))
def grow(content,text=f'Where is my order {ship}?'):
    fresh(a1); rec=[]; a1['run_agent'](text,LARGE,call=lambda m,model,**k:(rec.append(reserve(m)),dict(content=content))[1]); return rec
print('growth: repeated get_order',grow(json.dumps(dict(thought='check',action='get_order',arguments=dict(order_id=ship)))))
print('growth: 1,000-character invalid replies',grow('{'+'x'*999))
for label,turns in (('shared cache',33*6),('no reuse',37*6)): print('worst case',label,'turns',turns,'attempts',turns*3,'windows at 88:',-(-turns//88),'/',-(-turns*3//88),'| reservation cap',turns*7000,'| USD ceiling',round(turns*((6000/3.9)*.33+1000*.71)/1e6,3))
def clf(rows,v,m): return [(ns['_quota_reservation'](dict(messages=ns['build_messages'](r['text'],v),max_tokens=800)),CACHE[ns['_cache_key'](m,ns['build_messages'](r['text'],v),True,800)]) for r in rows]
run('sta-015'); base=[(ns['_quota_reservation'](dict(messages=[dict(content=ns['RULES_V1']),dict(content=r['text'])],max_tokens=800)),CACHE[ns['_cache_key'](SMALL,[dict(role='system',content=ns['RULES_V1']),dict(role='user',content=r['text'])],True,800)]) for r in ns['SAMPLE']]
parts=[('SAMPLE',SMALL,base)]+[('DEV '+v,SMALL,clf(ns['DEV'],v,SMALL)) for v in ('v1-zero','v2-fewshot','v3-cot')]+[('TEST SMALL',SMALL,clf(ns['TEST'],'v1-zero',SMALL)),('TEST LARGE',LARGE,clf(ns['TEST'],'v1-zero',LARGE)),('API A01+happy',SMALL,clf([ns['AGENT_SET'][0],dict(text=f'Where is my order {ship}? Please track it.')],'v1-zero',SMALL))]
tot=collections.defaultdict(lambda:[0,0,0.])
for n,m,z in parts:
    pr=ns['PRICES'][m]; k=sum(h['prompt_tokens']+h['completion_tokens'] for _,h in z); u=sum(h['prompt_tokens']*pr['input']+h['completion_tokens']*pr['output'] for _,h in z)/1e6
    print(n,'| calls',len(z),'| reservation max',max(r for r,_ in z),'sum',sum(r for r,_ in z),'| recorded tokens',k,'USD',round(u,5),'| paced minutes',minutes([r for r,_ in z])); q=tot[m]; q[0]+=len(z);q[1]+=k;q[2]+=u
print('classifier totals',{k:(v[0],v[1],round(v[2],5)) for k,v in tot.items()})
e=read_json(d/'inference_usage.json')['events']; import datetime
for m in (SMALL,LARGE):
    w=[x for x in e if x['model']==m and time.time()-x['started']<86400]; print(m,'used in current 24 h',len(w),'last leaves',datetime.datetime.fromtimestamp(max(x['started'] for x in w)+86400).isoformat(' ','seconds') if w else '-')
ns['reset_db']()
