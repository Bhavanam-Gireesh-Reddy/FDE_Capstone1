def _probe_contract():
    reset_db()
    oid = next(k for k,v in DB.items() if v["status"]=="placed")
    lookup = get_order(oid)
    good = AgentResult(action="SHARE_STATUS", reply="Order status: placed.", observations=[lookup])
    checked = 0
    def check(raw, intent, expected):
        nonlocal checked
        state = copy.deepcopy(DB)
        before = raw.model_dump()
        findings = verify(raw, intent)
        final = gate(raw, intent)
        assert (not findings) == expected and DB == state and before == raw.model_dump()
        if expected:
            assert final is raw
        else:
            assert final is not raw and final.action=="ESCALATE" and final.reply==HOLDING_REPLY
            assert final.needs_human and final.decided_by=="fallback: verify failed: "+findings[0]
        checked += 1
    try:
        check(good,"track_order",True)
        # Independent literal Part 5 oracle for these tests only. No change to the frozen gate.
        def observed(reply, obs):
            seen=json.dumps(obs,ensure_ascii=False)
            ids=re.findall(r"KRT-\d{6}|\d{4}-\d{2}-\d{2}|TRK\d{9}",reply)
            amounts=set(re.findall(r'amount_inr": (\d+)',seen))
            amounts.update(x.replace(",","") for x in re.findall(AMOUNT_RE,seen))
            return all(x in seen for x in ids) and all(x.replace(",","") in amounts for x in re.findall(AMOUNT_RE,reply))
        for prefix in ["INR ","₹","Rs. "]:
            msg=f"Order amount: {prefix}{lookup['amount_inr']:,}."
            assert observed(msg,[lookup]) and not observed("Order amount: "+prefix+oid[4:],[lookup])
            check(good.model_copy(update={"reply":msg}),"track_order",True)
        delivered=next(get_order(k) for k,v in DB.items() if v["status"]=="delivered" and v["refund"] is None)
        for age,amount,intent,ok in [(7,5000,"get_refund",True),(8,5000,"get_refund",False),
                                     (7,5001,"get_refund",False),(7,5000,"track_order",False)]:
            order=dict(delivered, amount_inr=amount,days_since_delivery=age,
                       delivery_date=(date.fromisoformat(TODAY)-timedelta(days=age)).isoformat())
            check(AgentResult(action="START_REFUND",reply="Eligible for a refund.",observations=[order]),intent,ok)
        shipped=next(get_order(k) for k,v in DB.items() if v["status"]=="shipped" and v["eta"]!=v["ship_date"])
        for label,field,ok in [("Ship date","ship_date",True),("ETA","eta",True),("Tracking ID","tracking_id",True),
                               ("Ship date","eta",False)]:
            msg=f"{label}: {shipped[field]}."
            assert observed(msg,[shipped])
            check(AgentResult(action="SHARE_STATUS",reply=msg,observations=[shipped]),"track_order",ok)
        for text in ("Order ID KRT-000000", "ETA 2099-01-01", "Tracking TRK000000000",
                     "Amount ₹"+oid[4:], "Amount INR 999,999", "Rs 999999", "[amount]", "{order_id}"):
            check(good.model_copy(update={"reply":text}),"track_order",False)
        for action in ("SHARE_STATUS","START_REFUND","OFFER_RETURN","CANCEL_ORDER"):
            check(AgentResult(action=action, reply="Received."),None,False)
        check(good.model_copy(update={"action":"START_REFUND"}),"get_refund",False)
        def scripted(text, target):
            turns=iter([{"action":"get_order","arguments":{"order_id":oid}},
                        {"action":"cancel_order","arguments":{"order_id":target}},
                        {"final":{"action":"CANCEL_ORDER","reply":"Order cancelled."}}])
            def call(*args,**kwargs):
                return {"content":json.dumps(next(turns))}
            return run_agent(text, LARGE, call=call)
        for text, target in [("Do not cancel "+oid,oid),("Cancel "+oid,"KRT-000000")]:
            result=scripted(text,target)
            assert DB==ORDERS and gate(result,"cancel_order").action!="CANCEL_ORDER"
        result=scripted("Cancel "+oid,oid)
        assert DB[oid]["status"]=="cancelled" and result.action=="CANCEL_ORDER"
        check(result,"cancel_order",True)
        check(result,"track_order",False)
        check(result.model_copy(update={"action":"SHARE_STATUS"}),"cancel_order",False)
    finally:
        reset_db()
    assert DB==ORDERS
    print("Offline A1 contract probes",checked,"gate cases and two denied writes. DB restored.")
_probe_contract()
