    _must_live()
    if "_TASK10_STARTED" in globals():
        raise RuntimeError("Review prior attempts before another assessment.")
    for model in (SMALL, LARGE):
        _phase3_require_budget(TEST, version, model=model)
    globals()["_TASK10_STARTED"] = True
    SHOW_LOGS = False
    start = len(LOG_LINES)
    try:
        measured = await _benchmark_stage({SMALL: TEST, LARGE: TEST}, version)
        for line in LOG_LINES[start:start+3]:
            print(line)
    finally:
        SHOW_LOGS = True
    if _QUOTA_TRIPPED:
        raise InferenceQuotaPause("Stop. No incomplete benchmark selection.")
    reports = score_benchmark(TEST, measured)
    TEST_RESULTS, CHOSEN_MODEL = reports, choose_benchmark_model(reports)
    _print_benchmark(reports)
    print("CHOSEN_MODEL =", CHOSEN_MODEL)
    return TEST_RESULTS, CHOSEN_MODEL

def _print_benchmark(reports):
    print_table([{"model":m, **reports[m], "tokens_per_ticket":format(reports[m]["tokens_per_ticket"],".2f"),
                  "cost_per_1k":format(reports[m]["cost_per_1k"],".6f")} for m in (SMALL, LARGE)],
        ["model","accuracy","invalid_rate","median_latency_ms","p95_latency_ms","tokens_per_ticket","cost_per_1k"])
    print_table([{"category":c, **{m:reports[m]["per_category"][c] for m in (SMALL,LARGE)}}
        for c in dict.fromkeys(CATEGORY_OF.values())], ["category", SMALL, LARGE])
