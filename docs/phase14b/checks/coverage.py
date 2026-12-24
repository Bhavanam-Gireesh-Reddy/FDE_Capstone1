"""Which notebook steps can the saved answers replay?"""
from common import *
def base():
    run('sta-015'); return ns['BASELINE_REPORT']['correct']
section('T1 SAMPLE',base)
def direct(rows,version,model):
    for r in rows:
        try: cached(ns['build_messages'](r['text'],version),model,call_id='x')
        except Miss: pass
for v in ('v1-zero','v2-fewshot','v3-cot'):
    section('T4 smoke '+v,lambda:direct(ns['DEV'][:3],v,SMALL)); section('T5 DEV '+v,lambda:direct(ns['DEV'],v,SMALL))
section('T9 demo',lambda:direct(ns['DEV'][:2],'v1-zero',SMALL))
section('T10 SMALL',lambda:direct(ns['TEST'],'v1-zero',SMALL)); section('T10 LARGE',lambda:direct(ns['TEST'],'v1-zero',LARGE))
for c in ('sta-029','sta-031','sta-034'): run(c)
defs=ast.parse(cells['phase7-agent-audit']); run('audit',cells['phase7-agent-audit'])
ship=next(o for o in ns['ORDER_IDS'] if ns['ORDERS'][o]['status']=='shipped')
happy=f'Where is my order {ship}? Please track it.'
other=next(r for r in ns['TEST'] if r['intent']=='OTHER')
from experiments.phase13.architectures import runtime as hist, A1
arms={'B0':ns,'A0':hist('A0'),'A1':A1.runtime('A1')}
for name,a in arms.items():
    if a is not ns:
        a['DB']=ns['DB']; a['ORDERS']=ns['ORDERS']
    def reset():
        ns['reset_db'](); a['DB']=ns['DB']
    per={}
    def play(text,intent):
        reset(); i=len(log); r=a['run_agent'](text,LARGE,call=cached); g=a['gate'](r,intent); reset(); return r,g,len(log)-i
    def agent():
        for t in ns['AGENT_SET']:
            r,g,n=play(t['text'],t['intent']); per[t['ticket_id']]=(r.action,g.action,n,r.decided_by,t['gold_action'])
    L=section(f'T8b AGENT_SET {name}',agent)
    missed=[k for k,v in per.items() if 'Miss' in v[3]]
    turns=collections.Counter(v[2] for v in per.values())
    print('   incomplete tickets',missed if len(missed)<20 else len(missed),'turn histogram',dict(turns))
    if not missed or name=='A0':
        print('   replayed (saved answers, not a new evaluation): gated',sum(v[1]==v[4] for v in per.values()),'raw',sum(v[0]==v[4] for v in per.values()))
    section(f'T7b demo {name}',lambda:[play(next(t for t in ns['AGENT_SET'] if t['ticket_id']==i)['text'],None) for i in ('A01','A10','A16')] and None)
    section(f'T11/12 agent part {name}',lambda:[play(happy,'track_order'),play(ns['AGENT_SET'][0]['text'],'track_order')] and None)
section('T11/12 classify',lambda:[direct([dict(text=happy),ns['AGENT_SET'][0],other],'v1-zero',SMALL)] and None)
