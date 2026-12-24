import type { Metadata } from "next";
import { AgentChart } from "@/components/agent-chart";
import { Badge, PageHeading, Panel } from "@/components/blocks";
import { CategoryChart } from "@/components/category-chart";
import { Evidence, EvidenceKey, RankBars } from "@/components/evidence";
import { agentRuns, measured, paired, prompts, svm } from "@/lib/evidence";
import { RecordedMetrics } from "@/components/recorded-metrics";
export const metadata: Metadata = { title: "Evaluation Lab" };
export default function Evaluations() {
  const {small, large} = measured;
  return <>
    <PageHeading title="Evaluation lab" description="How the classifiers and agents were tested, and what each number does and does not show."/>
    <Panel title="How to read the labels"><EvidenceKey/></Panel>
    <div className="dashboard-grid lower-grid">
      <Panel title="Intent classification against the target" description="60 unseen tickets for each model" action={<Evidence kind="live"/>}>
        <RankBars max={100} rows={[
          {label: "GPT-OSS 20B (chosen)", value: small.accuracy, shown: small.score + " · 83.33%", detail: small.escalation + "% sent to a person"},
          {label: "GPT-OSS 120B", value: large.accuracy, shown: large.score + " · 83.33%", detail: large.escalation + "% sent to a person"},
          {label: "Target", value: 85, shown: "51/60 · 85%", detail: "Both models missed it by one ticket", reference: true},
        ]}/>
      </Panel>
      <Panel title="Accuracy by category" description="GPT-OSS 20B. Four to 16 tickets per category"><CategoryChart/><div className="chart-legend"><span><i/> Accuracy</span> <span><span className="legend-dash"/> 85% target</span></div></Panel>
    </div>
    <Panel title="Prompt comparison" description="30 development tickets per prompt" action={<Evidence kind="live"/>}>
      <div className="table-scroll"><table><thead><tr><th>Prompt</th><th>Correct</th><th>Tokens / ticket</th><th>Cost / 1,000</th><th>Status</th></tr></thead><tbody>
        {prompts.map(row => <tr key={row.name}><td>{row.name}</td><td>{row.accuracy}</td><td>{row.tokens}</td><td>{row.cost}</td><td><Badge tone={row.name === "v1-zero" ? "green" : "neutral"}>{row.status}</Badge></td></tr>)}
      </tbody></table></div>
      <p className="panel-note" style={{paddingTop:12}}>All three tied. The official rule then picks the one that uses the fewest tokens.</p>
    </Panel>
    <Panel title="Agent versions on the same 32 tickets" description="Only A0 was a first attempt. B0 and A1 are retests, so they do not show how the agent would do on new tickets." action={<Evidence kind="live"/>}>
      <div className="split chart-table"><div><AgentChart/></div>
        <div className="table-scroll"><table><thead><tr><th>Version</th><th>Model</th><th>Final</th><th>API tests</th></tr></thead><tbody>
          {agentRuns.map(run => <tr key={run.name}><td><strong>{run.name}</strong><br/><small className="muted">{run.note}</small></td><td>{run.raw}/32</td><td>{run.final}/32</td><td>{run.api}</td></tr>)}
        </tbody></table></div></div>
    </Panel>
      <Panel title="Local SVM classifier: two different tests" description="A supplementary experiment, not part of the coursework score" action={<Evidence kind="offline"/>}>
        <RankBars max={100} rows={svm.map(row => ({...row, shown: `${row.correct}/${row.total} · ${row.value}%`}))}/>
        <p className="panel-note">The perfect score came from tickets in the same style as its training data. On newly written tickets it failed, so it was rejected. The language model was never run on the external set, so that set cannot rank the two.</p>
      </Panel>
      <Panel title="Three methods on the same 120 tickets" description="From the training dataset, so easier than real traffic">
        <div className="table-scroll"><table><thead><tr><th>Method</th><th>Labels right</th><th>Sent to a person</th><th>Right when kept</th><th>Wrongly sent to agent</th></tr></thead><tbody>
          {paired.map(row => <tr key={row.name}><td>{row.name}</td><td>{row.labels}</td><td>{row.escalated}</td><td>{row.accepted}</td><td>{row.wrongAdmissions}</td></tr>)}
        </tbody></table></div>
        <p className="panel-note" style={{paddingTop:12}}>The hybrid corrected no labels. It stopped 7 wrong handovers to the agent by sending 12 more tickets to people. LLM: measured live. SVM and hybrid: offline.</p>
      </Panel>
    <RecordedMetrics/>
  </>;
}
