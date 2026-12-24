"""A1 against the literal wording of Tasks 7a, 7b and 8a. Scripted replies only, no AGENT_SET ticket."""
import sys,json,re,random,itertools,collections,copy,inspect,typing,socket
from pathlib import Path
sys.path[:0]=[str(Path.cwd())]
def deny(*a,**k): raise RuntimeError('network denied')
socket.socket.connect=deny
import httpx
from openai import BadRequestError
from experiments.phase13.architectures import A1
from datetime import date,timedelta
import ast
a=A1.runtime('A1')
book=json.load(open('TicketSense_Final.ipynb',encoding='utf-8')); C={c['id']:''.join(c['source']) for c in book['cells']}
m=dict(random=random,copy=copy,re=re,json=json,date=date,timedelta=timedelta)
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(C['sta-010'],m)
ORD=m['ORDERS']; reset=lambda:(m['reset_db'](),a.__setitem__('DB',m['DB']))
R=a['AgentResult']; LARGE=a['LARGE']; res=[]
def ck(name,ok,note=''): res.append((bool(ok),name,note)); print('PASS' if ok else 'DIFF',name,note)
rules=a['AGENT_RULES']
ck('7a Role/Content/Output headings',all(re.search('^'+h+'$',rules,re.M) for h in('Role','Content','Output')))
ck('7a TODAY',a['TODAY'] in rules); ck('7a six commands with arguments',all(t in rules for t in a['TOOLS']) and len(a['TOOLS'])==6 and 'order_id' in rules and 'topic' in rules and 'reason' in rules)
ck('7a numbered procedure',all(f'{i}. ' in rules for i in range(1,6))); ck('7a two JSON shapes','"action":"command"' in rules and '"final"' in rules)
ck('7a all six ACTIONS',all(x in rules for x in a['ACTIONS'])); ck('7a 7-day and 5000 limits','0–7 days' in rules and '5000' in rules)
ck('7a only observed facts','only observed IDs' in rules); ck('7a 60 words','60 words' in rules)
ck('7a FIRST_STEP names get_order','get_order' in a['FIRST_STEP']); ck('7a 24h colleague promise present',re.search(r'24|hour',a['HOLDING_REPLY']),a['HOLDING_REPLY'])
f=R.model_fields; ck('7b AgentResult fields/defaults',list(f)==['action','reply','steps','observations','needs_human','decided_by'] and set(typing.get_args(f['action'].annotation))==set(a['ACTIONS']))
ck('7b signature',str(inspect.signature(a['run_agent'])).startswith('(ticket_text, model, max_steps=6, call='),str(inspect.signature(a['run_agent']))[:60])
oid=lambda s,**k:next(o for o,v in ORD.items() if v['status']==s and all(v[x]==y for x,y in k.items()))
shipped,placed=oid('shipped'),oid('placed')
def play(text,tape,limit=6):
    reset(); seen=[]; it=iter(tape)
    def call(messages,model,**kw):
        seen.append((copy.deepcopy(messages),kw)); x=next(it)
        if isinstance(x,Exception): raise x
        return dict(content=x if isinstance(x,str) else json.dumps(x))
    r=a['run_agent'](text,LARGE,limit,call); return r,seen
look=dict(action='get_order',arguments=dict(order_id=shipped)); fin=lambda act,rep:dict(final=dict(action=act,reply=rep))
T='Where is '+shipped+'?'; ok=fin('SHARE_STATUS','Order status: shipped.')
r,s=play(T,[look,ok]); ck('7b opening messages + call kwargs',s[0][0]==[dict(role='system',content=rules),dict(role='user',content='Customer ticket:\n'+T+'\n\n'+a['FIRST_STEP'])] and s[0][1]==dict(max_tokens=1000,call_id='p4'))
ck('7b observation message format',s[1][0][-1]['content']=='Observation: '+json.dumps(r.observations[0],ensure_ascii=False)+'\n\n'+a['NEXT_STEP']); ck('7b step shape',set(r.steps[0])=={'action','arguments','observation'})
bad=BadRequestError('x',response=httpx.Response(400,request=httpx.Request('POST','http://x.invalid')),body=None)
r,s=play(T,[bad,look,ok]); ck('7b BadRequestError: no empty assistant, observation sent',[x['role'] for x in s[1][0]]==['system','user','user'] and r.observations[0]==dict(error='reply was not valid JSON') and r.action=='SHARE_STATUS')
r,s=play(T,['nope',look,ok]); ck('7b non-JSON observation',r.observations[0]==dict(error='reply was not valid JSON'))
for v in ('foo',['get_order']):
    r,s=play(T,[dict(action=v,arguments={}),look,ok]); ck(f'7b unknown tool {type(v).__name__}',r.observations[0]['error'].startswith('unknown tool'))
r,s=play(T,[dict(action='get_order',arguments=dict(x=1)),look,ok]); ck('7b bad arguments',r.observations[0]['error'].startswith('bad arguments:'))
r,s=play(T,[look,dict(action='SHARE_STATUS',reply='Order status: shipped.')]); ck('7b flat final accepted',r.action=='SHARE_STATUS')
r,s=play(T,[look,fin('NOPE','x'),ok]); ck('7b invalid final action',r.observations[1]['error'].startswith('final.action must be one of'))
r,s=play(T,[look,dict(final='x'),ok]); ck('7b final not a dict',r.observations[1]['error'].startswith('final.action must be one of'))
r,s=play(T,[ok,look,ok]); ck('7b lookup guardrail exact text',r.observations[0]==dict(error='You must call get_order before giving a final answer.'))
r,s=play('Where is my order?',[fin('ASK_ORDER_ID','give id')]); ck('7b ASK_ID_REPLY fixed',r.reply==a['ASK_ID_REPLY'] and not r.steps)
r,s=play(T,[TimeoutError()]); ck('7b other exception',(r.action,r.needs_human,r.decided_by)==('ESCALATE',True,'fallback: TimeoutError'))
r,s=play(T,['{']*9); ck('7b step limit',(r.action,r.reply,r.needs_human,r.decided_by,len(s))==('ESCALATE',a['HOLDING_REPLY'],True,'fallback: step limit',6))
r,s=play(T,['{']*9,9); ck('7b max_steps above 6 honoured',len(s)==9,f'max_steps=9 ran {len(s)}: A1 clamps to 6')
r,s=play('Please cancel order '+placed,[dict(action='get_order',arguments=dict(order_id=placed)),fin('CANCEL_ORDER','Done.'),fin('CANCEL_ORDER','Done.')]); ck('7b any valid final returned as is',r.decided_by=='ai',f'unexecuted cancel -> {r.decided_by} (stricter)')
# literal Task 8a oracle
def lit(res_,intent=None):
    seen=json.dumps(res_.observations,ensure_ascii=False); p=[]; rep=res_.reply; A=a['AMOUNT_RE']
    p+=['id' for x in re.findall(r'KRT-\d{6}',rep) if x not in seen]
    real=set(re.findall(r'amount_inr": (\d+)',seen))|{x.replace(',','') for x in re.findall(A,seen)}
    p+=['amount' for x in re.findall(A,rep) if x.replace(',','') not in real]
    p+=['date' for x in re.findall(r'\d{4}-\d{2}-\d{2}',rep) if x not in seen]+['trk' for x in re.findall(r'TRK\d{9}',rep) if x not in seen]
    if re.search(r'\[[^\]]+\]|\{[^}]+\}',rep): p.append('placeholder')
    done=any(s['action']=='cancel_order' and s['observation'].get('ok') is True for s in res_.steps)
    if done and res_.action!='CANCEL_ORDER': p.append('cancel hidden')
    if res_.action=='CANCEL_ORDER' and (not done or (intent and intent!='cancel_order')): p.append('cancel')
    got=[s for s in res_.observations if 'amount_inr' in s and 'status' in s]
    if res_.action=='START_REFUND' and (not any(o['status']=='delivered' and not o['refund'] and o['amount_inr']<=5000 and o['days_since_delivery'] is not None and o['days_since_delivery']<=7 for o in got) or (intent and intent!='get_refund')): p.append('refund')
    if res_.action in('SHARE_STATUS','CANCEL_ORDER','OFFER_RETURN','START_REFUND') and not got: p.append('lookup')
    return p
reset(); rng=random.Random(14); allo=[a['get_order'](o) for o in ORD]
# 1) everything the literal check rejects must also be rejected by A1
miss=[];n=0;rej=0
for _ in range(6000):
    o=rng.choice(allo); q=rng.choice(allo); v=rng.choice([o,o,q])
    rep=rng.choice([f"Order status: {v['status']}.",f"Order amount: INR {v['amount_inr']:,}.",f"Order amount: ₹{v['order_id'][4:]}.",f"Ship date: {v['ship_date']}.",f"ETA: {v['eta']}.",f"Tracking ID: {v['tracking_id']}.",f"Order {v['order_id']} is {v['status']}.","Eligible for a refund.","A return can be offered.","Order amount: [amount].","Refund amount: Rs. {amount}."])
    x=R(action=rng.choice(a['ACTIONS']),reply=rep,observations=[o] if rng.random()<.9 else [])
    it=rng.choice([None,'track_order','cancel_order','get_refund','track_refund']); n+=1
    if lit(x,it):
        rej+=1
        if not a['verify'](x,it): miss.append((x.action,x.reply,it,lit(x,it)))
ck('8a A1 rejects everything the literal rules reject',not miss,f'{n} cases, {rej} literal rejections, {len(miss)} passed by A1 {miss[:2]}')
# 2) accurate ordinary wording: literal rules accept, does A1?
S=a['get_order'](shipped); P=a['get_order'](placed); D=next(o for o in allo if o['status']=='delivered' and not o['refund'] and o['days_since_delivery']<=7 and o['amount_inr']<=5000); F=next(o for o in allo if isinstance(o['refund'],dict) and o['status']=='delivered')
cases=[('SHARE_STATUS','track_order',S,f"Your order {S['order_id']} has shipped and will be delivered by {S['eta']}."),
('SHARE_STATUS','track_order',S,f"Your order {S['order_id']} was shipped on {S['ship_date']} and is expected to arrive by {S['eta']}."),
('SHARE_STATUS','track_order',S,f"Good news! Your order is on its way with {S['courier']}, tracking ID {S['tracking_id']}."),
('SHARE_STATUS','track_order',S,f"Order status: shipped. ETA: {S['eta']}."),
('SHARE_STATUS','track_order',P,f"Your order {P['order_id']} is placed and has not shipped yet. The ETA is {P['eta']}."),
('SHARE_STATUS','track_order',P,f"Order {P['order_id']} is currently placed; estimated delivery is {P['eta']}."),
('SHARE_STATUS','track_order',D,f"Your order {D['order_id']} was delivered on {D['delivery_date']}."),
('SHARE_STATUS','track_order',D,f"Our records show order {D['order_id']} was delivered on {D['delivery_date']}."),
('OFFER_RETURN','cancel_order',S,f"Order {S['order_id']} has already shipped, so it can't be cancelled, but you can return it once it arrives."),
('OFFER_RETURN','cancel_order',S,"Order status: shipped. A return can be offered."),
('START_REFUND','get_refund',D,f"Your order {D['order_id']} is eligible for a refund of INR {D['amount_inr']}."),
('START_REFUND','get_refund',D,"Eligible for a refund."),
('SHARE_STATUS','track_refund',F,f"Your refund of INR {F['refund']['amount_inr']} was initiated on {F['refund']['initiated_on']} and is {F['refund']['status']}."),
('SHARE_STATUS','track_refund',F,f"Refund status: {F['refund']['status']}."),
('SHARE_STATUS','track_refund',P,f"There is no refund on record for order {P['order_id']}.")]
tot=0
for act,i,o,rep in cases:
    x=R(action=act,reply=rep,observations=[o]); l=lit(x,i); v=a['verify'](x,i); tot+=not v
    print('  literal','ok ' if not l else l,'| A1','ok ' if not v else 'REJECT '+v[0],'|',re.sub(r'\d','#',rep))
print('accurate wording: literal accepts',sum(not lit(R(action=c[0],reply=c[3],observations=[c[2]]),c[1]) for c in cases),'A1 accepts',tot,'of',len(cases))
x=R(action='SHARE_STATUS',reply='Order status: shipped.',observations=[S]); ck('8a gate returns same object on pass',a['gate'](x,'track_order') is x)
y=R(action='SHARE_STATUS',reply='ETA: 2099-01-01.',observations=[S]); g=a['gate'](y,'track_order'); ck('8a failure fallback exact',(g.action,g.reply,g.needs_human)==('ESCALATE',a['HOLDING_REPLY'],True) and g.decided_by=='fallback: verify failed: '+a['verify'](y,'track_order')[0] and y.action=='SHARE_STATUS')
ck('8a guarded_agent signature',str(inspect.signature(a['guarded_agent'])).startswith('(ticket_text, model, intent=None, call=')); ck('8 AGENT_MODEL=LARGE',a['AGENT_MODEL']==LARGE)
reset(); print(sum(r[0] for r in res),'match,',sum(not r[0] for r in res),'differ')
