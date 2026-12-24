import type { Metadata } from "next";
import { Activity, Database, ShieldCheck } from "lucide-react";
import { Badge, Metric, PageHeading, Panel } from "@/components/blocks";
export const metadata: Metadata = { title: "System Health" };
export default function Health() {
  return <>
    <PageHeading title="System health" description="What this demo can reach, and the limits used during the live runs." action={<Badge tone="violet">Demo Mode</Badge>}/>
    <div className="metrics health-metrics">
      <Metric label="Ticket adapter" value="Local" detail="Browser or offline API" icon={<Activity size={17}/>}/>
      <Metric label="Review state" value="Local" detail="Browser or server memory" icon={<Database size={17}/>}/>
      <Metric label="Provider access" value="Inactive" detail="Demo service has no provider client" icon={<ShieldCheck size={17}/>}/>
    </div>
    <Panel title="Request limits used in the live runs" description="For each model. Recorded in December 2026" action={<Badge>Historical</Badge>}>
      <div className="table-scroll"><table><thead><tr><th>Limit</th><th>Free account</th><th>TicketSense&apos;s own cap</th></tr></thead><tbody>
        <tr><td>Requests per minute</td><td>10</td><td>8</td></tr><tr><td>Requests per day</td><td>100</td><td>90</td></tr>
        <tr><td>Tokens per minute</td><td>8,000</td><td>7,000</td></tr><tr><td>Tokens per day</td><td>200,000</td><td>180,000</td></tr>
      </tbody></table></div>
    </Panel>
    <Panel title="Reliability controls" description="Frozen capstone behavior"><ul className="list-copy"><li>One request at a time. Each has a 30-second timeout and at most three tries.</li><li>A rate-limit error stops the run instead of retrying.</li><li>Any model failure ends in the human queue, never a server error.</li><li>This page shows recorded facts. It does not contact Groq.</li></ul></Panel>
  </>;
}
