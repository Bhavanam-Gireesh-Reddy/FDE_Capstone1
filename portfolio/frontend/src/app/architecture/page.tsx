import type { Metadata } from "next";
import { Activity, ArrowRight, Braces, Cpu, GitBranch, KeyRound, ListChecks, MessagesSquare, PackageCheck, ShieldCheck, TicketCheck, UserRoundCheck } from "lucide-react";
import { ArchitectureExplorer } from "@/components/architecture-explorer";
import { Badge, PageHeading, Panel } from "@/components/blocks";

export const metadata: Metadata = { title: "Architecture" };
const flow = [
  {icon:TicketCheck,title:"Input validation",detail:"FastAPI validates TicketIn and assigns a correlation ID."},
  {icon:Cpu,title:"Intent intelligence",detail:"Parse the constrained classification result and its confidence."},
  {icon:GitBranch,title:"Deterministic routing",detail:"Supported high-confidence intents enter the order workflow."},
  {icon:Braces,title:"Bounded ReAct",detail:"The existing controller proposes a tool or action within its step limit."},
  {icon:KeyRound,title:"Pre-execution policy",detail:"Check eligibility, customer authorization and order-target binding."},
  {icon:PackageCheck,title:"Business tools",detail:"Read or change the mock database only through six approved tools."},
  {icon:ListChecks,title:"Receipt reconciliation (B0)",detail:"If a cancellation succeeded, correct the final label to match. This departs from Task 8a."},
  {icon:MessagesSquare,title:"Rebuilt reply (B0)",detail:"Write the factual parts from the fields the tools returned."},
  {icon:ShieldCheck,title:"Verification",detail:"Check order, field values, state and receipt. It reads known wording only."},
  {icon:UserRoundCheck,title:"Human escalation",detail:"Send a fixed holding reply when problems remain. The handover is simulated."},
  {icon:ArrowRight,title:"API delivery",detail:"Return TicketOut with request ID, action, reply and escalation flag."},
  {icon:Activity,title:"Reliability and telemetry",detail:"Preserve bounded retries, model pacing, cache and structured logs."},
];
export default function Architecture() {
  return <>
    <PageHeading title="Architecture" description="How the selected version, B0, handles a support request from start to finish." action={<Badge>Frozen implementation</Badge>}/>
    <Panel title="Request processing" description="The steps describe the notebook application. The portfolio uses a browser mock or an isolated local API.">
      <ol className="architecture-flow">{flow.map(({icon:Icon,title,detail}) => <li key={title}><div className="metric-icon"><Icon size={21}/></div><div><h3>{title}</h3><p>{detail}</p></div></li>)}</ol>
    </Panel>
    <ArchitectureExplorer/>
    <Panel title="Proposed, not built" action={<Badge tone="amber">Future</Badge>}><ul className="list-copy"><li>Sign-in, so customers can only change their own orders.</li><li>A lasting review queue with real staff.</li><li>Real order and payment systems, with protection against repeated actions.</li><li>Monitoring, load tests and a deployment.</li></ul></Panel>
    <Panel title="How this website connects"><div className="adapter-flow"><span>Browser form</span><ArrowRight size={16}/><span>Ticket + engine</span><ArrowRight size={16}/><span>Mock or local service</span><ArrowRight size={16}/><span>TicketOut + optional demo details</span></div></Panel>
  </>;
}
