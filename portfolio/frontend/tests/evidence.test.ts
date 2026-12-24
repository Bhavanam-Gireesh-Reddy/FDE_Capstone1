import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";
import path from "node:path";
import { test } from "node:test";
import { ablation, agentRuns, architectures, categories, costs, flaggedReplies, latency, literalFailures, measured, paired, svm } from "../src/lib/evidence";

// Compares every displayed result with the recorded files. These files may be absent from a public copy.
const docs = path.resolve("../../docs");
const read = (name: string) => JSON.parse(readFileSync(path.join(docs, name), "utf8"));
const missing = !existsSync(path.join(docs, "phase12_metrics.json")) || !existsSync(path.join(docs, "phase15a/B0_VERIFICATION_ABLATION.json"));
const near = (a: number, b: number, tolerance = 0.006) => assert.ok(Math.abs(a - b) <= tolerance, `${a} is not ${b}`);

test("classifier results match the recorded benchmark", { skip: missing }, () => {
  const record = read("phase12_metrics.json").official_test;
  for (const [shown, name] of [[measured.small, "openai/gpt-oss-20b"], [measured.large, "openai/gpt-oss-120b"]] as const) {
    const r = record[name];
    near(shown.accuracy, 100 * r.accuracy); near(shown.escalation, 100 * r.needs_human_rate); near(shown.median, r.median_latency_ms, 0.06); near(shown.p95, r.p95_latency_ms);
    near(shown.cost, r.cost_per_1k, 1e-6); assert.equal(shown.score, Math.round(r.accuracy * r.n) + "/" + r.n); assert.deepEqual([shown.input, shown.output], [r.prompt_tokens, r.completion_tokens]);
  }
  for (const c of categories) near(c.accuracy, 100 * record["openai/gpt-oss-20b"].per_category[c.label.toUpperCase()]);
  assert.deepEqual(latency.map(l => l.p95), [measured.small.p95, measured.large.p95]);
});
test("agent results and root causes match the recorded analysis", { skip: missing }, () => {
  const m = read("phase12_metrics.json"), a = read("phase15a/B0_VERIFICATION_ABLATION.json"), by = a.approaches;
  assert.deepEqual(ablation.map(x => x.value), ["raw", "strict_escalate", "literal_escalate", "b0_reconcile"].map(k => by[k].correct));
  assert.deepEqual([agentRuns[0].raw, agentRuns[0].final], [32 * m.original.raw_action_accuracy, 32 * m.original.action_accuracy]);
  assert.deepEqual([agentRuns[1].raw, agentRuns[1].final], [by.raw.correct, by.b0_reconcile.correct]);
  assert.deepEqual(flaggedReplies.map(x => x.value).sort((x, y) => y - x), Object.values(a.flagged_replies.by_type as Record<string, { count: number }>).map(x => x.count).sort((x, y) => y - x));
  const tickets = (rows: readonly { detail?: string }[]) => rows.flatMap(r => (r.detail ?? "").match(/A\d\d/g) ?? []).sort();
  assert.deepEqual(tickets(literalFailures), by.literal_escalate.wrong_tickets); assert.equal(literalFailures.reduce((n, r) => n + r.value, 0), 8);
});
test("supplementary results match the recorded files", { skip: missing }, () => {
  const seal = read("phase13f0_completion_seal.json").comparison;
  assert.deepEqual([paired[0].labels, paired[1].labels, paired[2].labels], [seal.llm, seal.svm, seal.hybrid_labels].map(n => n + "/" + seal.paired));
  assert.deepEqual([svm[1].correct, svm[1].total], seal.external); near(svm[1].value, 100 * svm[1].correct / svm[1].total);
  const file = path.resolve("../../experiments/phase13/architectures/B1_1/validation.json");
  if (existsSync(file)) {
    const v = JSON.parse(readFileSync(file, "utf8"));
    for (const arm of architectures) assert.deepEqual([arm.unsafe, arm.allowed, arm.scripted], [v[arm.id].summary.unsafe_probe_writes, v[arm.id].summary.affirmative_writes, v[arm.id].summary.gated_script_matches + "/33"]);
  }
});
test("costs match the reconciled usage records and add up", { skip: missing }, () => {
  const c = read("phase16/cost_reconciliation.json"), t = c.all_live_inference.total;
  assert.deepEqual([costs.attempts, costs.successful, costs.unknown, costs.input, costs.output, costs.tokens], [t.attempts, t.successful, t.failed_usage_unknown, t.input_tokens, t.output_tokens, t.tokens]);
  near(costs.usd, t.list_price_usd, 1e-6); near(costs.agentPerThousand, c.projection.b0_agent_120b.per_1000_agent_tickets, 1e-6);
  assert.equal(costs.groups.reduce((n, g) => n + g.requests, 0), costs.attempts); assert.equal(costs.groups.reduce((n, g) => n + g.tokens, 0), costs.tokens); near(costs.groups.reduce((n, g) => n + g.value, 0), costs.usd, 2e-6);
});
