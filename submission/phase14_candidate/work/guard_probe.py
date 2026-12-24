"""Ephemeral transport test. Run after outputs, inside the network-denied worker."""
def probe(ns,loop):
    from types import SimpleNamespace as obj
    from pathlib import Path
    import asyncio, time, json
    state_dir=Path('fixture-only')
    state_dir.mkdir()
    ledger=state_dir/'inference_usage.json'
    ledger.write_text(json.dumps(dict(version=1,events=[],models={})))
    sm,lg=ns['SMALL'],ns['LARGE']
    room={sm:[100,200000],lg:[100,200000]}
    review=dict(ledger_sha256=ns['_sha'](ledger.read_bytes()),checked_at=time.time(),
                exclusive=True,complete_rolling_history=True,available=room)
    ns.update(CACHE_DIR=state_dir, _QUOTA_LEDGER_PATH=ledger,SESSION=state_dir,
              CACHE_PATH=str(state_dir/'fixture.json'),SHOW_LOGS=False)
    def check_block(f):
        try: f()
        except ns['InferenceQuotaPause']: return
        raise AssertionError("expected pause")
    for adjustment in [dict(checked_at=0),dict(exclusive=False),dict(ledger_sha256="wrong")]:
        (state_dir/'review.json').write_text(json.dumps(dict(review,**adjustment)))
        check_block(lambda: ns['_review'](time.time()))
    (state_dir/'review.json').write_text(json.dumps(review))
    ns['_reviewed']=ns['_review'](time.time())
    check_block(lambda: ns['_review_room'](ns['_quota_load'](),sm,91,100))
    check_block(lambda: ns['_review_room'](ns['_quota_load'](),lg,1,180001))
    active=peak=0
    calls=[]
    def raw(**kw):
        calls.append(kw["model"])
        raise ns['make_api_error']("429")
    async def araw(**kw):
        nonlocal active,peak
        active+=1
        peak=max(active,peak)
        calls.append(kw['model'])
        await asyncio.sleep(.02)
        active-=1
        parsed=obj(choices=[obj(message=obj(content=json.dumps(ns['_valid_label'])))],
                   usage=obj(prompt_tokens=10,completion_tokens=2))
        return obj(headers={},parse=lambda:parsed)
    def sdk(f):
        return obj(chat=obj(completions=obj(create=None,with_raw_response=obj(create=f))))
    ns.update(client=sdk(raw),aclient=sdk(araw),MODE="live",_armed=True)
    ns['_quota_install']()
    rows=[dict(ticket_id="fixture",text="synthetic")]
    results=loop.run_until_complete(ns['_benchmark_stage']({sm:rows,lg:rows},"v1-zero"))
    assert all(results[m][0]['valid'] for m in room) and len(calls)==2 and peak==1
    events=ns['_quota_load']()['events']
    assert len(events)==2 and all(ns['_quota_daily_charge'](e)==12 and e['reserved_tokens']>12 for e in events)
    # Advance a fixture timestamp beyond the minute to exercise sync stop without sleeping.
    snapshot=ns['_quota_load']()
    for event in snapshot["events"]:event["started"]-=90
    ns['_quota_save'](snapshot)
    for m in [sm,lg]:
        check_block(lambda:ns['llm'](ns['build_messages']("synthetic","v1-zero"),m))
    events=ns['_quota_load']()['events']
    assert len(calls)==3 and len(events)==3 and events[-1]['status']=="RateLimitError"
    assert ns['_QUOTA_TRIPPED'] and ns['_quota_daily_charge'](events[-1])==events[-1]['reserved_tokens']
    print("Mock SDK only: review denials, quota reserves, serialized peak 1, settlement, 429 latch and no retry passed")
