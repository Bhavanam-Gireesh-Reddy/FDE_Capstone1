import { Badge } from "@/components/blocks";

const kinds = {
  live: ["Measured live", "green"], replay: ["Replay of saved answers", "violet"], counterfactual: ["What-if replay", "amber"],
  scripted: ["Scripted test", "neutral"], simulated: ["Simulated", "neutral"], projected: ["Projection", "neutral"], offline: ["Measured offline", "violet"],
} as const;
export type EvidenceKind = keyof typeof kinds;
export function Evidence({kind}: {kind: EvidenceKind}) {
  const [text, tone] = kinds[kind];
  return <Badge tone={tone}>{text}</Badge>;
}
export function EvidenceKey() {
  return <dl className="evidence-key">{([
    ["live", "Real requests to the Groq models."], ["replay", "The live run's own answers, analysed again."], ["offline", "Run locally, without a language model."], ["counterfactual", "Real saved answers, scored under a rule that never ran live."],
    ["scripted", "Prepared answers test the code, not the model."], ["projected", "Calculated from measured averages."],
  ] as const).map(([kind, text]) => <div key={kind}><dt><Evidence kind={kind}/></dt><dd>{text}</dd></div>)}</dl>;
}
export type Row = { label: string; value: number; detail?: string; shown?: string; kind?: EvidenceKind; reference?: boolean };
export function RankBars({rows, max, unit = ""}: {rows: readonly Row[]; max: number; unit?: string}) {
  return <ul className="rank-bars">{rows.map(row => <li key={row.label}>
    <div className="rank-label"><span>{row.label}</span><strong>{row.shown ?? row.value + unit}</strong></div>
    <div className="rank-track" aria-hidden="true"><div className={row.reference ? "rank-reference" : ""} style={{width: 100 * row.value / max + "%"}}/></div>
    {(row.detail || row.kind) && <div className="rank-note">{row.kind && <Evidence kind={row.kind}/>}{row.detail && <small>{row.detail}</small>}</div>}
  </li>)}</ul>;
}
