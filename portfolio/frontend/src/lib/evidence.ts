// Final TicketSense V1 results. tests/evidence.test.ts checks these values against the recorded files in docs/.
export const measured = {
  asOf: "December 23, 2026",
  small: { score: "50/60", accuracy: 83.33, escalation: 23.33, median: 497.2, p95: 613.3, input: 25736, output: 3079, cost: 0.091393 },
  large: { score: "50/60", accuracy: 83.33, escalation: 26.67, median: 585, p95: 1347.7, input: 25736, output: 3325, cost: 0.180894 },
  firstAgent: { score: "11/32", accuracy: 34.38, catches: 15, violations: 0, unauthorized: 0, count: 32 },
  offline: { score: "26/32", accuracy: 81.25 },
  revised: { score: "26/32", accuracy: 81.25, catches: 18 },
  api: { b0: "5/5", a1: "4/5" },
} as const;

export const categories = [
  { label: "Order", accuracy: 87.5 },
  { label: "Refund", accuracy: 75 },
  { label: "Shipping", accuracy: 100 },
  { label: "Delivery", accuracy: 62.5 },
  { label: "Cancel", accuracy: 75 },
  { label: "Other", accuracy: 91.67 },
];

export const prompts = [
  { name: "v1-zero", accuracy: "28/30", tokens: "476.53", cost: "$0.090226", status: "Frozen winner" },
  { name: "v2-fewshot", accuracy: "28/30", tokens: "694.47", cost: "$0.127262", status: "Measured" },
  { name: "v3-cot", accuracy: "28/30", tokens: "518.93", cost: "$0.099980", status: "Measured" },
];

// Live runs on the same 32 tickets. "Raw" is the model's own action. "Final" is after that version's checker.
export const agentRuns = [
  { name: "A0", raw: 24, final: 11, api: "Not run", note: "First official run" },
  { name: "B0", raw: 24, final: 26, api: "5/5", note: "Selected for V1. Second attempt" },
  { name: "A1", raw: 26, final: 7, api: "4/5", note: "Strict version. Comparison run" },
] as const;

export const ablation = [
  { label: "Raw model decisions", value: 24, kind: "live" },
  { label: "B0 checks, escalate if flagged", value: 8, kind: "counterfactual" },
  { label: "Literal Task 8a, escalate if flagged", value: 24, kind: "counterfactual" },
  { label: "B0 as built", value: 26, kind: "live" },
] as const;

export const literalFailures = [
  { label: "Unnecessary escalation by the model", value: 4, detail: "A06, A13, A30, A31" },
  { label: "Right work, wrong final label", value: 2, detail: "A09, A10. The two tickets B0 corrects" },
  { label: "Blocked by B0's own consent guard", value: 2, detail: "A11, A12" },
];

export const flaggedReplies = [
  { label: "False alarm about wording or format", value: 15, detail: "Every stated fact was right" },
  { label: "Final label did not match the tool result", value: 2, detail: "A09, A10" },
  { label: "Real date, wrong meaning", value: 1, detail: "A26. Refund start date given as the credit date" },
];

// Each row is a different test. Bars share a 0-100% scale only.
export const svm = [
  { label: "Same dataset, unseen tickets", correct: 120, total: 120, value: 100 },
  { label: "New synthetic tickets, external style", correct: 46, total: 130, value: 35.38 },
];

export const paired = [
  { name: "LLM (v1-zero, SMALL)", labels: "100/120", escalated: "32 (26.7%)", accepted: "76/88", wrongAdmissions: 7, missed: 5 },
  { name: "SVM", labels: "120/120", escalated: "24 (20.0%)", accepted: "96/96", wrongAdmissions: 0, missed: 0 },
  { name: "Hybrid: escalate on disagreement", labels: "100/120", escalated: "44 (36.7%)", accepted: "76/76", wrongAdmissions: 0, missed: 5 },
] as const;

export const architectures = [
  { id: "A0", role: "First version", live: "11/32", scripted: "27/33", unsafe: 3, allowed: 4,
    flow: ["Model answers", "Checker reads the answer", "Flagged: holding reply and human", "Clean: sent unchanged"],
    summary: "Follows the Task 8a gate rule. Its checker rejected many true replies because of their wording." },
  { id: "B0", role: "Selected for V1", live: "26/32", scripted: "32/33", unsafe: 3, allowed: 4,
    flow: ["Model answers", "Label corrected if a cancellation succeeded", "Reply rebuilt from tool results", "Rebuilt reply checked", "Problems: holding reply and human"],
    summary: "The best measured final score. It departs from Task 8a, because it rebuilds flagged replies instead of escalating them." },
  { id: "A1", role: "Strict comparison", live: "7/32", scripted: "28/33", unsafe: 0, allowed: 4,
    flow: ["Model answers", "Stricter consent check before any cancellation", "Checker reads the answer", "Flagged: holding reply and human", "Clean: sent unchanged"],
    summary: "Follows the Task 8a gate rule and blocked every unsafe probe. Live, its checker blocked 19 replies whose action was right." },
  { id: "B1", role: "Research only", live: "Not run", scripted: "30/33", unsafe: 0, allowed: 1,
    flow: ["Model answers", "Whole-message consent grammar", "Receipt matched to the request", "Reply rebuilt and checked"],
    summary: "Very strict consent rules. It refused three of four legitimate cancellation requests." },
  { id: "B1.1", role: "Research only", live: "Not run", scripted: "30/33", unsafe: 0, allowed: 4,
    flow: ["Model answers", "Consent grammar that allows greetings and short reasons", "Receipt matched to the request", "Reply rebuilt and checked"],
    summary: "Fixes B1's refusals on the probes. It has no live result." },
] as const;

export const costs = {
  attempts: 632, successful: 626, unknown: 6, input: 405079, output: 36089, tokens: 441168, usd: 0.126637,
  groups: [
    { label: "Coursework runs, December 15 to 20", value: 0.084526, requests: 379, tokens: 278115 },
    { label: "Research: A1 live evaluation", value: 0.024068, requests: 73, tokens: 66837 },
    { label: "Research: 120-ticket comparison", value: 0.010949, requests: 120, tokens: 57526 },
    { label: "Research: extra prompt trials", value: 0.007094, requests: 60, tokens: 38690 },
  ],
  agentPerThousand: 0.901577,
};

export const latency = [
  { name: "GPT-OSS 20B", median: 497.2, p95: 613.3 },
  { name: "GPT-OSS 120B", median: 585, p95: 1347.7 },
];

export const limitations = [
  "Intent accuracy is 50/60 (83.33%). The 85% target was missed.",
  "The first official agent score is 11/32. The 26/32 is a second attempt on the same tickets, not independent evidence.",
  "B0 departs from Task 8a. With the literal rule, the same saved answers score 24/32 (75%).",
  "B0 allowed 3 of 11 unauthorized cancellations in adversarial tests on a mock database.",
  "The SVM scored 46/130 on external-style tickets, so it is not used for routing.",
  "Orders, refunds and human handover are simulated. Nothing has been deployed or load tested.",
];
