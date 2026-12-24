import type { Metadata } from "next";
import { Clock3, Coins, DollarSign, Send } from "lucide-react";
import { Metric, PageHeading, Panel } from "@/components/blocks";
import { GroupedBars } from "@/components/charts";
import { Evidence, RankBars } from "@/components/evidence";
import { costs, latency, measured } from "@/lib/evidence";
export const metadata: Metadata = { title: "Cost and Latency" };
const number = (value: number) => value.toLocaleString("en-US");
export default function Costs() {
  const {small, large} = measured;
  return <>
    <PageHeading title="Cost and latency" description="Every live request in the project, counted once from the usage records."/>
    <div className="metrics">
      <Metric label="Model requests" value={String(costs.attempts)} detail={costs.successful + " succeeded. " + costs.unknown + " failed"} icon={<Send size={17}/>}/>
      <Metric label="Known tokens" value={number(costs.tokens)} detail={number(costs.input) + " in, " + number(costs.output) + " out"} icon={<Coins size={17}/>}/>
      <Metric label="Value at list price" value={"$" + costs.usd.toFixed(3)} detail="An estimate, not a bill" icon={<DollarSign size={17}/>}/>
      <Metric label="Typical response" value={small.median + " ms"} detail="GPT-OSS 20B, median of 60" icon={<Clock3 size={17}/>}/>
    </div>
    <div className="dashboard-grid lower-grid">
      <Panel title="Where the requests went" description="Value at list price, US dollars" action={<Evidence kind="live"/>}>
        <RankBars max={costs.groups[0].value} rows={costs.groups.map(row => ({label: row.label, value: row.value, shown: "$" + row.value.toFixed(4), detail: `${number(row.tokens)} tokens in ${row.requests} requests`}))}/>
      </Panel>
      <Panel title="Response time on 60 tickets" description="Milliseconds, without waiting for rate limits" action={<Evidence kind="live"/>}>
        <GroupedBars data={latency} max={1500} ticks={[0,500,1000,1500]} unit=" ms" series={[{key:"median",name:"Median",color:"var(--chart)"},{key:"p95",name:"95th percentile",color:"var(--chart-2)"}]}
          label={latency.map(row => `${row.name}: median ${row.median} ms, 95th percentile ${row.p95} ms`).join("; ")}/>
      </Panel>
    </div>
    <div className="dashboard-grid lower-grid">
      <Panel title="What it might cost at volume" description="Calculated from test averages at list price" action={<Evidence kind="projected"/>}>
        <div className="table-scroll"><table><thead><tr><th>Step</th><th>Per 1,000 tickets</th><th>Per 5,000 tickets</th></tr></thead><tbody>
          <tr><td>Classify, 20B</td><td>${small.cost.toFixed(3)}</td><td>${(small.cost * 5).toFixed(2)}</td></tr>
          <tr><td>Classify, 120B</td><td>${large.cost.toFixed(3)}</td><td>${(large.cost * 5).toFixed(2)}</td></tr>
          <tr><td>B0 agent, 120B</td><td>${costs.agentPerThousand.toFixed(2)}</td><td>${(costs.agentPerThousand * 5).toFixed(2)}</td></tr>
        </tbody></table></div>
        <p className="panel-note" style={{paddingTop:12}}>The agent row applies only to tickets that reach the agent. Hosting, storage and staff are not included. Kartly&apos;s 5,000 tickets a day are fictional.</p>
      </Panel>
      <Panel title="Waiting is the real limit"><ul className="list-copy">
        <li>The free account allowed about 100 requests and 200,000 tokens a day for each model. Classifying 5,000 tickets would need about 2.4 million tokens.</li>
        <li>In the 120-ticket comparison, a typical request took 0.6 seconds on the network and 8.4 seconds with waiting.</li>
        <li>Repeat runs read saved answers. They use no new tokens and are not counted again here.</li>
        <li>Six failed requests have no usage record, so the true total may be slightly higher.</li>
        <li>No invoice was checked, so the amount actually charged is not known.</li>
      </ul></Panel>
    </div>
  </>;
}
