"""Task 12 needs the order ID in the reply. How often did the model's own status replies include it? Counts only."""
from common import *
for c in ('sta-029','sta-031','sta-034'): run(c)
from experiments.phase13.architectures import runtime as hist, A1
a0=hist('A0'); a0['ORDERS']=ns['ORDERS']
for name,a in (('A0',a0),('B0',ns)):
    n=k=0
    for t in ns['AGENT_SET']:
        def call(m,model,max_tokens=800,call_id=None,**kw):
            key=ns['_cache_key'](model,m,True,max_tokens); h=(CACHE.get(b0_key('audit',t['ticket_id'],key)) if name=='B0' else None) or CACHE.get(key)
            if h is None: raise Miss()
            return dict(h)
        ns['reset_db'](); a['DB']=ns['DB']; r=a['run_agent'](t['text'],LARGE,call=call)
        if r.action=='SHARE_STATUS': n+=1; k+=bool(re.search(r'KRT-\d{6}',r.reply))
    print(name,'model-written SHARE_STATUS replies',n,'containing an order ID',k)
ns['reset_db']()
ship=next(o for o in ns['ORDER_IDS'] if ns['ORDERS'][o]['status']=='shipped'); text=f'Where is my order {ship}? Please track it.'
def saved(m,model,max_tokens=800,call_id=None,**kw):
    h=CACHE.get(ns['_cache_key'](model,m,True,max_tokens))
    if h is None: raise Miss()
    return dict(h)
raw=ns['run_agent'](text,LARGE,call=saved); g=ns['gate'](raw,'track_order')
print('B0 happy path: ID in model wording',ship in raw.reply,'| ID after B0 rewrite',ship in g.reply)
rules=A1.runtime('A1')['AGENT_RULES']; print('A1 rules lines mentioning IDs:',[l.strip() for l in rules.splitlines() if re.search(r'\bIDs?\b',l)])
