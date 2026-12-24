async def _probe_batches():
    global SHOW_LOGS
    old, start = SHOW_LOGS, len(LOG_LINES)
    SHOW_LOGS = False
    started, entered, active, peak = set(), asyncio.Event(), 0, 0
    transport = asyncio.Lock()
    rows = [{"ticket_id":f"fixture-{n}","text":"synthetic status"} for n in range(60)]
    async def fake(messages, model, **kw):
        nonlocal peak, active
        async with transport:
            active += 1
            peak = max(active,peak)
            await asyncio.sleep(0)
            active -= 1
            return dict(content=json.dumps(_valid_label),prompt_tokens=1,completion_tokens=1,
                        latency_ms=0,cached=False)
    async def batch(items, version, model):
        started.add(model)
        if len(started)==2:
            entered.set()
        await asyncio.wait_for(entered.wait(),2)
        return await classify_batch(items, version, model, call=fake)
    try:
        predictions=await _benchmark_stage({SMALL:rows, LARGE:rows},"v1-zero",batch)
        assert started=={SMALL,LARGE} and peak==1
        for m in started:
            assert [r["ticket_id"] for r in predictions[m]]==[r["ticket_id"] for r in rows]
            assert all(r["valid"] and r["attempts"]==1 for r in predictions[m])
        assert len(LOG_LINES)-start == 120
        print("Fixture only · concurrent model batches",len(started),"· ordered logs",len(LOG_LINES)-start,
              "· serialized mock peak",peak)
        assert backoff_seconds(1,4)==4 and 2<=backoff_seconds(1)<=3
        attempts=0
        async def transient(*a,**kw):
            nonlocal attempts
            attempts+=1
            if attempts<=2:
                raise make_api_error("429")
            return await fake(*a,**kw)
        async def fatal(*a,**kw):
            raise ValueError()
        recovered,=await classify_batch(rows[:1],"v1-zero",SMALL,call=transient)
        failed,=await classify_batch(rows[:1],"v1-zero",SMALL,call=fatal)
        assert recovered["valid"] and recovered["attempts"]==3
        assert not failed["valid"] and failed["needs_human"] and failed["attempts"]==1
        assert len(LOG_LINES)-start==122
        assert all("synthetic status" not in line for line in LOG_LINES[start:])
        print("Simulated retry recovery",recovered["attempts"],"attempts · fatal fallback",failed["attempts"])
    finally:
        SHOW_LOGS=old
        del LOG_LINES[start:]
await _probe_batches()
