def historical_totals(h):
    print("Recorded outcome counts", h["statuses"])
    total = cost = 0
    for scope, model, attempts, successes, ip, op in h["usage"]:
        usd = estimate_cost(ip, op, PRICES[model]["input"], PRICES[model]["output"])
        print(scope, model, "attempts", attempts, "successes", successes,
              "unknown", attempts-successes, "input", ip, "output", op, "USD", round(usd,8))
        total += ip+op
        cost += usd
    print("Known tokens", total, "· estimated USD", round(cost,8))
    for key in ("A0","B0","B0_API"):
        print("Historical",key,h[key])
historical_totals(json.loads(_payload))
