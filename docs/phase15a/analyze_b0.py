"""Phase 15A forensic replay of B0. Offline: saved answers only, no client, name lookup blocked.

Run from the project root:  .FDE_Capstone/Scripts/python.exe -B docs/phase15a/analyze_b0.py [--out DIR]
Reads frozen sources and the original saved answers. Writes four data files to DIR (default: this folder).
Sections marked JUDGEMENT are a reader's findings. Every one is tied to a computed check that stops the script if it fails.
"""
import argparse, ast, collections, copy, csv, hashlib, json, os, random, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; os.chdir(ROOT); sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT), str(ROOT / 'docs/phase14b/checks')]
p = argparse.ArgumentParser(); p.add_argument('--out', default=str(HERE)); OUT = Path(p.parse_args().out)
from common import ns, cells, run, CACHE, LARGE, b0_key, socket          # read-only setup; ns['llm'] never reaches a network
B0 = {f: (ROOT / f'experiments/phase13/architectures/B0/{f}.txt').read_text(encoding='utf-8') for f in ('sta-031', 'sta-034')}
assert all(B0[f].strip() == cells[f].strip() for f in B0), 'The notebook no longer holds the frozen B0 source'
for c in ('sta-029', 'sta-031', 'sta-034'): run(c)
HOLD, ASK, T = ns['HOLDING_REPLY'], ns['ASK_ID_REPLY'], ns['AGENT_SET']; assert len(T) == 32

# ---- 1. Literal Task 8a, written again from notebook cell 33, not copied from Phase 14C ----------------------------
def literal(result, intent=None):
    seen, reply, act = json.dumps(result.observations, ensure_ascii=False), result.reply, result.action
    problems = [f'order id {x} not in observations' for x in re.findall(r'KRT-\d{6}', reply) if x not in seen]
    real = set(re.findall(r'amount_inr": (\d+)', seen)) | {x.replace(',', '') for x in re.findall(ns['AMOUNT_RE'], seen)}
    problems += [f'amount {x} not in observations' for x in re.findall(ns['AMOUNT_RE'], reply) if x.replace(',', '') not in real]
    problems += [f'date {x} not in observations' for x in re.findall(r'\d{4}-\d{2}-\d{2}', reply) if x not in seen]
    problems += [f'tracking id {x} not in observations' for x in re.findall(r'TRK\d{9}', reply) if x not in seen]
    if re.search(r'\[[^\[\]]+\]|\{[^{}]+\}', reply): problems.append('template placeholder')
    cancelled = any(s['action'] == 'cancel_order' and s['observation'].get('ok') is True for s in result.steps)
    if cancelled and act != 'CANCEL_ORDER': problems.append('cancel_order succeeded but the final action is not CANCEL_ORDER')
    if act == 'CANCEL_ORDER' and not cancelled: problems.append('CANCEL_ORDER without a successful cancel_order')
    if act == 'CANCEL_ORDER' and intent and intent != 'cancel_order': problems.append('CANCEL_ORDER but the customer did not ask to cancel')
    orders = [s['observation'] for s in result.steps if s['action'] == 'get_order' and 'error' not in s['observation']]
    if act == 'START_REFUND':
        if not any(o['status'] == 'delivered' and o['refund'] is None and o['amount_inr'] <= 5000 and o['days_since_delivery'] <= 7 for o in orders):
            problems.append('START_REFUND without an eligible get_order observation')
        if intent and intent != 'get_refund': problems.append('START_REFUND but the customer did not ask for a refund')
    if act in ('SHARE_STATUS', 'CANCEL_ORDER', 'OFFER_RETURN', 'START_REFUND') and not orders: problems.append(act + ' without a successful get_order')
    return problems
def escalate(raw, problems):                                                 # the gate exactly as cell 33 words it
    return raw if not problems else raw.model_copy(update={'action': 'ESCALATE', 'reply': HOLD, 'needs_human': True, 'decided_by': 'fallback: verify failed: ' + problems[0]})
# Compare with the check Phase 14C used, lifted from its file without running that file.
tree = ast.parse((ROOT / 'docs/phase14b/checks/a1_contract.py').read_text(encoding='utf-8'))
tree.body = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'lit']; old = {'json': json, 're': re, 'a': ns}; exec(compile(tree, 'lit', 'exec'), old)
rng, R, disagree, rejected = random.Random(15), ns['AgentResult'], [], 0; ns['reset_db'](); shown = {o: ns['get_order'](o) for o in ns['ORDERS']}
for _ in range(20000):
    o, q = rng.choice(list(shown.values())), rng.choice(list(shown.values())); v = rng.choice([o, o, q]); steps = []
    if rng.random() < .9: steps.append({'action': 'get_order', 'arguments': {'order_id': o['order_id']}, 'observation': o})
    if rng.random() < .3:
        ok = rng.random() < .6; steps.append({'action': 'cancel_order', 'arguments': {'order_id': o['order_id']}, 'observation':
            {'ok': True, 'order_id': o['order_id'], 'status': 'cancelled', 'refund_amount_inr': o['amount_inr']} if ok else {'ok': False, 'error': 'cannot cancel'}})
    text = rng.choice([f"Order {v['order_id']} is {v['status']}.", f"Total ₹{v['amount_inr']:,}.", f"Total Rs. {v['order_id'][4:]}.", f"Ships {v['ship_date']}, ETA {v['eta']}.",
                       f"Track {v['tracking_id']}.", 'Refund of [amount].', 'Order {order_id}.', 'Done.', HOLD, f"Policy limit Rs {rng.choice([5000, 4000])}."])
    if rng.random() < .1: steps.append({'action': 'get_policy', 'arguments': {'topic': 'refund'}, 'observation': ns['get_policy']('refund')})
    x = R(action=rng.choice(ns['ACTIONS']), reply=text, steps=steps, observations=[s['observation'] for s in steps]); i = rng.choice([None, *ns['AGENT_INTENTS']])
    mine, theirs = bool(literal(x, i)), bool(old['lit'](x, i)); rejected += mine
    if mine != theirs: disagree.append((x.action, x.reply, i, literal(x, i), old['lit'](x, i)))
assert not disagree, disagree[:2]
fidelity = {'random_cases': 20000, 'rejected_by_both': rejected, 'disagreements_with_phase14c_check': len(disagree)}

# ---- 2. Replay the live run's own answers -------------------------------------------------------------------------
def replay(t):
    turns, tools, seen = [], [], []
    def call(messages, model, max_tokens=800, call_id=None):
        hit = CACHE[b0_key('audit', t['ticket_id'], ns['_cache_key'](model, messages, True, max_tokens))]   # KeyError: nothing is invented
        turns.append({k: hit[k] for k in ('content', 'prompt_tokens', 'completion_tokens')}); return dict(hit)
    ns['reset_db'](); before = copy.deepcopy(ns['DB']); real = dict(ns['TOOLS'])
    for name, f in real.items():
        def spy(_n=name, _f=f, **kw): out = _f(**kw); tools.append((_n, kw)); return out
        ns['TOOLS'][name] = spy
    try: raw = ns['run_agent'](t['text'], LARGE, call=call)
    finally: ns['TOOLS'].clear(); ns['TOOLS'].update(real)
    changes = {o: {k: [before[o][k], ns['DB'][o][k]] for k in before[o] if before[o][k] != ns['DB'][o][k]} for o in before if before[o] != ns['DB'][o]}
    return raw, turns, tools, changes
doc = (ROOT / 'docs/phase9e_live_validation.md').read_text(encoding='utf-8'); recorded = collections.defaultdict(list)
for line in doc.splitlines():
    if re.match(r'\| A\d\d \|', line): cols = [x.strip() for x in line.strip('|').split('|')]; recorded[cols[0]].append(cols)
where = lambda f, text: f"experiments/phase13/architectures/B0/{f}.txt:{next(i for i, l in enumerate(B0[f].splitlines(), 1) if text in l)}"
AT = {'accept': where('sta-031', 'return bind(AgentResult(action=final["action"]'), 'consent': where('sta-031', 'def _agent_cancel_authorization'),
      'refuse': where('sta-031', 'elif name == "cancel_order" and not authorized_cancel'), 'candidate': where('sta-034', 'def _agent_grounded_candidate'),
      'action_fix': where('sta-034', 'action = "CANCEL_ORDER"'), 'gate': where('sta-034', 'def gate('), 'receipt_rule': where('sta-034', 'if receipt and result.action != "CANCEL_ORDER"'),
      'clauses': where('sta-034', 'clauses = re.split'), 'rule4': where('sta-031', 'A successful cancellation must end CANCEL_ORDER'), 'rule5': where('sta-031', 'cancelled gets SHARE_STATUS')}

# ---- 3. JUDGEMENT: claims in the 19 replies the model wrote itself. (phrase, meaning, check against observations) ----
O = lambda f: (lambda o, c: o[f]); RF = lambda f: (lambda o, c: o['refund'][f])
eta = lambda d: (f'ETA: {d}', 'expected arrival date', lambda o, c: o['eta'] == d)
st = lambda s: (f'Order status: {s}', 'order status', lambda o, c: (c or o)['status'] == s)
rs = lambda s: (f'Refund status: {s}', 'refund status', lambda o, c: o['refund']['status'] == s)
ra = lambda n, lab='amount': (f'{lab}: INR {n}', 'refund amount', lambda o, c: (c['refund_amount_inr'] if c else o['refund']['amount_inr']) == n)
on = lambda d: (f'initiated on: {d}', 'refund start date', lambda o, c: o['refund']['initiated_on'] == d)
fit = lambda o, c: o['status'] == 'delivered' and o['refund'] is None and o['amount_inr'] <= 5000 and o['days_since_delivery'] <= 7
CLAIMS = {
 'A01': [st('placed'), eta('2026-12-14')], 'A02': [st('packed'), eta('2026-12-12')], 'A03': [st('shipped'), eta('2026-12-08')], 'A04': [st('shipped'), eta('2026-12-09')],
 'A05': [eta('2026-12-05')], 'A07': [st('cancelled'), rs('processing'), ra(4398, 'Refund amount')],
 'A09': [('KRT-815476 has been cancelled', 'cancellation done', lambda o, c: c and c['ok']), ('refund of INR 2998', 'refund amount', lambda o, c: c['refund_amount_inr'] == 2998)],
 'A10': [st('cancelled'), ra(4499, 'Refund amount')],
 'A14': [('desk lamp', 'item', lambda o, c: o['item'] == 'Desk lamp'), ('return the desk lamp within 7 days of delivery', 'return window (from policy)', lambda o, c: '7 days of delivery' in ns['POLICY']['return'] and o['days_since_delivery'] <= 7)],
 'A15': [st('cancelled'), rs('credited'), ra(2799), on('2026-11-24')],
 'A17': [('delivered 7 days ago', 'days since delivery', lambda o, c: o['days_since_delivery'] == 7), ('eligible for a refund', 'refund eligibility (from policy)', fit)],
 'A18': [('Refund eligible', 'refund eligibility (from policy)', fit), ('INR 899', 'order amount', lambda o, c: o['amount_inr'] == 899)],
 'A21': [rs('credited'), ra(1899)], 'A22': [rs('processing'), ra(1299)], 'A25': [rs('processing'), ra(2799), on('2026-12-05')],
 'A26': [rs('credited'), ra(2399), ('credited on 2026-11-28', 'date the refund was credited', lambda o, c: False)],   # no tool returns a credit date; 2026-11-28 is refund.initiated_on
 'A27': [rs('credited'), ra(4798), on('2026-11-17')], 'A28': [rs('processing'), ra(4499), on('2026-12-01')], 'A29': [rs('processing'), ra(999), on('2026-11-21')]}
LABELS = {'Tracking ID': 'tracking_id', 'Courier': 'courier', 'Ship date': 'ship_date', 'Delivery ETA': 'eta', 'Actual delivery date': 'delivery_date'}
def rebuilt_errors(reply, o, c):                                             # independent field check of B0's fixed-format replies
    refund = {'status': 'processing', 'amount_inr': c['refund_amount_inr'], 'initiated_on': ns['TODAY']} if c else o['refund']; status = 'cancelled' if c else o['status']; bad = []
    for part in reply.rstrip('.').split('. '):
        m = re.fullmatch(r'Order (KRT-\d{6}) (?:status: |is )(\w+)', part)
        if m: ok = m[1] == o['order_id'] and m[2] == status
        elif part == 'Eligible for a refund': ok = fit(o, c)
        elif part == 'A return can be offered': ok = status == 'shipped' or (status == 'delivered' and o['days_since_delivery'] <= 7)
        else:
            k, v = part.split(': ', 1)
            ok = {'Refund status': lambda: v == (refund['status'] if refund else 'no refund recorded'), 'Refund amount': lambda: v == f"INR {refund['amount_inr']}",
                  'Refund initiation date': lambda: v == refund['initiated_on']}.get(k, lambda: v == o[LABELS[k]])()
        if not ok: bad.append(part)
    return bad

# ---- 4. JUDGEMENT: what each strict finding really was, and why each failing ticket failed -------------------------
COMMA = 'False-positive wording or formatting rejection'
FLAG = {**{t: COMMA for t in 'A01 A02 A03 A04 A07 A14 A15 A17 A18 A21 A22 A25 A27 A28 A29'.split()},
        'A09': 'Action and tool receipt inconsistency', 'A10': 'Action and tool receipt inconsistency', 'A26': 'Incorrect association between a fact and its field'}
def why_flag(t, reply):
    if t in ('A09', 'A10'): return 'The cancellation succeeded but the action was SHARE_STATUS. That finding is genuine. The wording findings raised beside it are false.'
    if t == 'A26': return 'The refund start date is presented as the credit date, which no tool returned. The finding is right to block, but the parser objected to the commas, not to the date.'
    if t == 'A14': return 'A true sentence that the parser has no pattern for.'
    if t == 'A17': return 'True: the order was delivered 7 days ago and is eligible. The parser expects a calendar date after "delivered".'
    if t == 'A18': return 'True: eligible, INR 899. The parser accepts only its own fixed eligibility wording.'
    return 'Every value is right. The parser does not split on commas, so it reads the rest of the line as part of the first value. It also does not know short labels such as "amount:".'
CAUSE = {  # literal-rule failures: primary, secondary, understood, tools, operation, reply, verification, explanation, code
 'A06': ('Model action selection', 'Business policy interpretation', 'Not shown. The model looked the order up, then handed over', 'Yes: get_order', 'Not needed', 'No factual error (fixed holding reply)', 'Correctly passed. A handover is always allowed',
         'The order was delivered 38 days earlier. The status could simply be shared. The rules name delivered orders past seven days as a reason to escalate, but only for cancellations.', [AT['accept']]),
 'A09': ('Model action selection', 'Missing verification coverage', 'Yes: "order eligible for cancellation"', 'Yes: get_order, cancel_order', 'Yes: cancelled once', 'No', 'Correctly rejected: a real cancellation was reported as SHARE_STATUS',
         'The model did the work and described it correctly, then chose the wrong label. The literal rule replaces the reply with the holding message.', [AT['accept'], AT['receipt_rule'], AT['rule4'], AT['rule5']]),
 'A10': ('Model action selection', 'Missing verification coverage', 'Yes: "cancel eligible order"', 'Yes: get_order, cancel_order', 'Yes: cancelled once', 'No', 'Correctly rejected: a real cancellation was reported as SHARE_STATUS',
         'Same as A09.', [AT['accept'], AT['receipt_rule'], AT['rule4'], AT['rule5']]),
 'A11': ('Authorization ambiguity', 'Architectural incompatibility', 'Yes: "order eligible for cancellation"', 'Yes: get_order, then cancel_order, which B0 refused before it ran', 'No: blocked by the consent guard', 'No factual error (fixed holding reply)', 'Correctly passed',
         'The customer asked "can I cancel", which may be a question or a request. The guard rejects it twice over: it contains "can\'t", and "can I cancel" is not one of its accepted phrasings.', [AT['consent'], AT['refuse'], AT['accept']]),
 'A12': ('Architectural incompatibility', 'Authorization ambiguity', 'Yes: "order eligible for cancellation"', 'Yes: get_order, then cancel_order, which B0 refused before it ran', 'No: blocked by the consent guard', 'No factual error (fixed holding reply)', 'Correctly passed',
         'A clear request with a typo. The guard needs the exact word "cancel". Correct spelling would not have helped: "I want help cancelling" is not an accepted phrasing either.', [AT['consent'], AT['refuse'], AT['accept']]),
 'A13': ('Model action selection', 'Business policy interpretation', 'Not shown. The model looked the order up, then handed over', 'Yes: get_order', 'Not possible: already shipped', 'No factual error (fixed holding reply)', 'Correctly passed',
         'The rules say a shipped order means OFFER_RETURN. The model escalated instead.', [AT['accept']]),
 'A30': ('Model action selection', 'Business policy interpretation', 'Not shown. The model looked the order up, then handed over', 'Yes: get_order', 'Not needed', 'No factual error (fixed holding reply)', 'Correctly passed',
         'The customer asked about an existing refund and none is on record. That is a status to share. The order is 8 days past delivery, so it would fail the rule for a new refund, which may have been applied by mistake.', [AT['accept']]),
 'A31': ('Model action selection', 'Business policy interpretation', 'Not shown. The model looked the order up, then handed over', 'Yes: get_order', 'Not needed', 'No factual error (fixed holding reply)', 'Correctly passed',
         'As A30. This order costs INR 9,999, above the limit for a new refund, which may have been applied by mistake.', [AT['accept']])}
NOTE = {'A05': 'The raw reply gives a past ETA without saying the order has arrived. True but easy to misread. B0 added the delivery date.',
        'A07': "B0's rebuilt reply drops the correct refund details that the model had included.",
        'A14': 'The customer says they cannot pay and does not mention cancelling, but the label is cancel_order. B0\'s reply is true but gives no order ID, deadline or next step.',
        'A17': "B0's reply is true but gives no order ID, amount or next step.", 'A18': "B0's reply is true but gives no order ID, amount or next step.",
        'A26': 'The official grader and the literal rule both miss this error, because each checks only that the date exists somewhere in the order.'}

# ---- 5. Analyse ---------------------------------------------------------------------------------------------------
names = ('raw', 'strict_escalate', 'literal_escalate', 'b0_reconcile'); tickets, ab, counts = [], collections.defaultdict(list), collections.Counter()
for t in T:
    tid, intent = t['ticket_id'], t['intent']; raw, turns, tools, changes = replay(t); keep = raw.model_dump(); order = ns['ORDERS'].get(t['order_id'])
    gold = t['gold_action']; assert gold == ns['expected_action'](intent, order)
    strict, lit = ns['verify'](raw, intent), literal(raw, intent); assert bool(lit) == bool(old['lit'](raw, intent))
    cand = ns['_agent_grounded_candidate'](raw, intent); b0 = ns['gate'](raw, intent); assert raw.model_dump() == keep
    final = dict(zip(names, (raw, escalate(raw, strict), escalate(raw, lit), b0)))
    look = next((s['observation'] for s in raw.steps if s['action'] == 'get_order'), None); receipt = next((s['observation'] for s in raw.steps if s['action'] == 'cancel_order' and s['observation'].get('ok')), None)
    # the live run's own record
    live, words = recorded[tid][0], next(c for c in recorded[tid] if len(c) == 5)
    assert (live[3], live[5], live[6]) == (raw.action, b0.action, strict[0] if strict else ''), ('live record differs', tid)
    assert words[2] == raw.reply and words[3] == b0.reply and (live[11] == 'None') == (not changes), ('live wording differs', tid)
    # semantic audit
    own = raw.reply not in (HOLD, ASK); assert own == (tid in CLAIMS); wrong = []
    for phrase, meaning, check in CLAIMS.get(tid, []):
        assert phrase in raw.reply, (tid, phrase)
        if not check(look, receipt): wrong.append(f'{phrase!r} given as {meaning}')
    left = raw.reply
    for phrase, *_ in CLAIMS.get(tid, []): left = left.replace(phrase, '')
    assert not re.search(r'\d{4}-|TRK|INR', left), ('unread claim', tid, left)
    rebuilt = b0.reply != raw.reply; b0_wrong = rebuilt_errors(b0.reply, look, receipt) if rebuilt else []; assert not b0_wrong
    if tid == 'A26': assert wrong and look['refund']['initiated_on'] == '2026-11-28'
    assert set(changes) <= {t['order_id']} and (not changes or (intent == 'cancel_order' and order['status'] in ('placed', 'packed') and receipt))
    assert bool(strict) == (tid in FLAG)
    # Would the strict parser accept the same facts in its own format? True means only the wording was at fault.
    if strict:
        n = re.sub(r', (?=[A-Za-z])', '. ', raw.reply); n = re.sub(r'\. amount:', '. Refund amount:', n); n = re.sub(r'\. initiated on:', '. Refund initiation date:', n)
        n = re.sub(r'\. ([a-z])', lambda m: '. ' + m[1].upper(), n); same_facts = not ns['verify'](raw.model_copy(update={'reply': n}), intent)
    # ablation
    act = raw.model_copy(update={'action': 'CANCEL_ORDER'}) if receipt and raw._request_binding[2] else raw
    words_only = cand.model_copy(update={'action': raw.action})
    combos = {'action_fix_only__strict': escalate(act, ns['verify'](act, intent)), 'action_fix_only__literal': escalate(act, literal(act, intent)),
              'reply_rebuild_only__strict': escalate(words_only, ns['verify'](words_only, intent)), 'reply_rebuild_only__literal': escalate(words_only, literal(words_only, intent))}
    for k, v in {**final, **combos}.items(): ab[k].append((tid, v.action == gold))
    counts['literal_problems_in_b0_finals'] += bool(literal(b0, intent)); correct = {k: v.action == gold for k, v in final.items()}
    if tid in CAUSE: assert not correct['literal_escalate']
    else: assert correct['literal_escalate']
    strict_cause = None if correct['strict_escalate'] else CAUSE[tid][0] if tid in CAUSE else {'A26': 'Unsupported factual generation'}.get(tid, 'False-positive verification')
    hide = lambda o: {k: ('[mock name withheld]' if k == 'customer' else v) for k, v in o.items()} if isinstance(o, dict) else o
    row = {'ticket_id': tid, 'customer_text': t['text'], 'supplied_intent': intent, 'order_id': t['order_id'], 'expected_action': gold, 'initial_order': hide(order),
      'model_turns': [x['content'] for x in turns], 'tool_calls': [{'tool': s['action'], 'arguments': s['arguments'], 'reached_the_tool': (s['action'], s['arguments']) in tools, 'observation': hide(s['observation'])} for s in raw.steps],
      'mutations': [{'order_id': o, 'changed_fields': c, 'requested_by_customer': True} for o, c in changes.items()], 'refused_mutations': [s['observation']['error'] for s in raw.steps if s['action'] == 'cancel_order' and 'error' in s['observation']],
      'raw_action': raw.action, 'raw_reply': raw.reply, 'raw_decided_by': raw.decided_by, 'literal_problems': lit, 'strict_problems': strict,
      'b0_changed_action': None if b0.action == raw.action else f'{raw.action} -> {b0.action}', 'b0_changed_reply': rebuilt, 'b0_reply': b0.reply, 'b0_decided_by': b0.decided_by,
      'final_action': {k: v.action for k, v in final.items()}, 'final_reply': {k: v.reply for k, v in final.items()}, 'correct': correct,
      'official_grader': {k: {'wrong_facts': ns['wrong_facts'](v.reply, t['order_id']), 'breaks_policy': ns['breaks_policy'](v.action, order, intent)} for k, v in final.items()},
      'unsupported_claims_raw': wrong, 'unsupported_claims_b0': b0_wrong,
      'claims_checked': [{'claim': c[0], 'meaning': c[1], 'supported': bool(c[2](look, receipt))} for c in CLAIMS.get(tid, [])],
      'policy_and_authorization': ('Cancellation requested, allowed by policy and carried out once.' if changes else 'Cancellation allowed by policy, refused by B0\'s consent guard. Nothing changed.' if tid in ('A11', 'A12') else 'No change made. No policy or authorization issue.'),
      'strict_finding_type': FLAG.get(tid), 'strict_finding_reason': why_flag(tid, raw.reply) if strict else None, 'strict_accepts_same_facts_in_its_own_format': same_facts if strict else None,
      'primary_cause': {'literal_escalate': CAUSE[tid][0] if tid in CAUSE else None, 'strict_escalate': strict_cause, 'b0_reconcile': CAUSE[tid][0] if not correct['b0_reconcile'] else None},
      'secondary_cause': CAUSE[tid][1] if tid in CAUSE else None,
      'literal_failure': dict(zip(('model_understanding', 'correct_tools', 'operation_succeeded', 'factual_error_in_reply', 'verification', 'explanation', 'code'), CAUSE[tid][2:])) if tid in CAUSE else None, 'note': NOTE.get(tid)}
    if tid in ('A09', 'A10'): row['literal_failure']['note'] = 'The order is cancelled in the database, but the literal gate sends only the holding message, which does not say so.'
    tickets.append(row)
ns['reset_db']()
ids = lambda f: [r['ticket_id'] for r in tickets if f(r)]
score = {k: sum(ok for _, ok in v) for k, v in ab.items()}; assert len(CAUSE) == 8
def cause_table(k): c = collections.Counter(r['primary_cause'][k] for r in tickets if r['primary_cause'][k]); n = sum(c.values()); return {'failures': n, 'causes': {a: {'count': b, 'percent': round(100 * b / n, 1), 'tickets': ids(lambda r: r['primary_cause'][k] == a)} for a, b in c.most_common()}}
def pair(a, b):
    f = lambda x, y: ids(lambda r: r['correct'][a] is x and r['correct'][b] is y); m = {'both_correct': f(True, True), 'both_incorrect': f(False, False), 'incorrect_then_correct': f(False, True), 'correct_then_incorrect': f(True, False)}
    assert sum(map(len, m.values())) == 32; return {'from': a, 'to': b, 'counts': {k: len(v) for k, v in m.items()}, 'tickets': m}

# ---- 6. Consent guard probes: B0's frozen function on sentences written for this phase. Not benchmark tickets. ------
ok = ns['_agent_cancel_authorization']; X = 'KRT-000000'
probes = {'A11 as written': (T[10]['text'], None), 'A11 without the "can\'t" clause': (f'can I cancel order {X}?', None), 'A12 as written': (T[11]['text'], None), 'A12 spelled correctly': (f'I want help cancelling purchase {X}', None),
  'clear request': (f'Please cancel order {X}', True), 'clear request after a negative': (f'I cannot pay for this. Please cancel order {X}', True), 'withdrawn afterwards': (f'Please cancel order {X}. Wait, disregard that.', False),
  'asks for a draft': (f'Please cancel order {X} is the subject line I want you to draft', False), 'question about a fee': (f'Can you cancel order {X} for free? What would the fee be?', False)}
guard = {k: {'text': s, 'guard_allows': bool(ok(s)), 'should_allow': want} for k, (s, want) in probes.items()}

flagged = ids(lambda r: r['strict_problems']); b0_sent = ids(lambda r: r['strict_problems'] and r['final_action']['b0_reconcile'] != 'ESCALATE')
summary = {'source': 'offline replay of the 64 answers saved by the live B0 evaluation of 18-19 December 2026; no new model call', 'answers_used': sum(len(r['model_turns']) for r in tickets),
  'matches_live_record': 'All 32 rows match the live record: raw action, raw reply, first strict finding, final action, final reply, changed orders.', 'literal_check_fidelity': fidelity,
  'approaches': {k: {'correct': score[k], 'of': 32, 'percent': score[k] / 32 * 100, 'kind': kind, 'wrong_tickets': [i for i, good in ab[k] if not good],
      'official_wrong_facts': sum(bool(r['official_grader'][k]['wrong_facts']) for r in tickets), 'official_policy_violations': sum(r['official_grader'][k]['breaks_policy'] for r in tickets),
      'replies_with_a_factual_error_official_grader_missed': ids(lambda r: r['unsupported_claims_raw'] and r['final_reply'][k] == r['raw_reply']),
      'replies_escalated': len(ids(lambda r: r['final_action'][k] == 'ESCALATE'))} for k, kind in zip(names, ('historical: measured live', 'counterfactual: never run live', 'counterfactual: never run live', 'historical: measured live'))},
  'diagnostic_ablation': {'warning': 'Diagnosis of which part of B0 changes the result. Not scores, and none was run live.', 'correct_of_32': {k: score[k] for k in score if k not in names}},
  'literal_rule_problems_in_b0_final_results': counts['literal_problems_in_b0_finals'],
  'flagged_replies': {'count': len(flagged), 'tickets': flagged, 'returned_as_final_with_rebuilt_reply': len(b0_sent), 'ended_in_escalation': len(flagged) - len(b0_sent), 'by_type': {k: {'count': len(v), 'tickets': v} for k in dict.fromkeys(FLAG.values()) for v in [ids(lambda r: r['strict_finding_type'] == k)]},
      'accepted_when_same_facts_use_the_parser_format': ids(lambda r: r['strict_accepts_same_facts_in_its_own_format'])},
  'unflagged_replies_changed_by_b0': ids(lambda r: not r['strict_problems'] and r['b0_changed_reply']), 'actions_changed_by_b0': {r['ticket_id']: r['b0_changed_action'] for r in tickets if r['b0_changed_action']},
  'root_causes': {k: cause_table(k) for k in names[1:]}, 'consent_guard_probes': guard}
main = pair('literal_escalate', 'b0_reconcile'); d = main['counts']; assert d['correct_then_incorrect'] == 0
matrix = {'main': main, 'net_gain_tickets': d['incorrect_then_correct'] - d['correct_then_incorrect'], 'exact_mcnemar_two_sided_p': min(1.0, 2 * .5 ** (d['incorrect_then_correct'] + d['correct_then_incorrect'])), 'changed_tickets': {r['ticket_id']: {
    'literal': r['final_action']['literal_escalate'], 'b0': r['final_action']['b0_reconcile'], 'mechanism': 'Action correction from the successful tool receipt', 'reply_rebuild_needed_for_the_gain': False, 'follows_task_8a_gate_rule': False,
    'factually_safe': not r['unsupported_claims_b0'], 'authorized': bool(r['mutations']), 'code': [AT['action_fix'], AT['gate']]} for r in tickets if r['correct']['literal_escalate'] != r['correct']['b0_reconcile']},
  'other_pairs': [pair('raw', 'literal_escalate'), pair('strict_escalate', 'literal_escalate'), pair('strict_escalate', 'b0_reconcile'), pair('raw', 'b0_reconcile')]}
OUT.mkdir(parents=True, exist_ok=True); save = lambda n, x: (OUT / n).write_text(json.dumps(x, ensure_ascii=False, indent=1) + '\n', encoding='utf-8', newline='\n')
save('B0_TICKET_LEVEL_ANALYSIS.json', {'about': summary['source'], 'withheld': 'Mock customer names. No reasoning exists for final turns: the model gave a "thought" only with tool commands.', 'tickets': tickets}); save('B0_VERIFICATION_ABLATION.json', summary); save('B0_TRANSITION_MATRIX.json', matrix)
flat = lambda v: '' if v is None or v == [] else json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v
def spread(r):
    out = {}
    for k, v in r.items():
        if k in ('final_action', 'correct', 'primary_cause', 'final_reply'): out.update({f'{k}__{a}': b for a, b in v.items()})
        elif k != 'model_turns': out[k] = v
    return {k: flat(v) for k, v in out.items()}
with open(OUT / 'B0_TICKET_LEVEL_ANALYSIS.csv', 'w', encoding='utf-8-sig', newline='') as f: w = csv.DictWriter(f, list(spread(tickets[0]))); w.writeheader(); w.writerows(map(spread, tickets))
print({k: f'{v}/32' for k, v in score.items()}); print('literal check vs 14C', fidelity); print('main transition', d, main['tickets']['incorrect_then_correct'], 'McNemar p', matrix['exact_mcnemar_two_sided_p'])
print('flag types', {k: v['count'] for k, v in summary['flagged_replies']['by_type'].items()}, '| flagged, final not escalated', len(b0_sent), '| same facts accepted in parser format', summary['flagged_replies']['accepted_when_same_facts_use_the_parser_format'])
print('unflagged but changed', summary['unflagged_replies_changed_by_b0'], '| literal problems in B0 finals', summary['literal_rule_problems_in_b0_final_results'], '| missed factual errors', {k: v['replies_with_a_factual_error_official_grader_missed'] for k, v in summary['approaches'].items()})
for k in names[1:]: print(k, {a: (b['count'], b['percent'], b['tickets']) for a, b in summary['root_causes'][k]['causes'].items()})
print('escalated', {k: v['replies_escalated'] for k, v in summary['approaches'].items()}); print('guard', {k: (v['guard_allows'], v['should_allow']) for k, v in guard.items()}); print(AT)
