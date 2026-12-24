"use client";
import { useState } from "react";
import { Check, CircleMinus, ShieldAlert } from "lucide-react";
import { Badge, PageHeading, Panel } from "@/components/blocks";
import { traces } from "@/lib/traces";
export default function Explorer() {
  const [selected,setSelected] = useState(traces[0].id);
  const trace = traces.find(item => item.id === selected) ?? traces[0];
  return <>
    <PageHeading title="Agent explorer" description="Step through made-up examples of how a request is handled, including two known weaknesses." action={<Badge tone="violet">Simulated traces</Badge>}/>
    <div className="split review-split">
      <Panel title="Demo traces"><div className="queue-list">{traces.map(item => <button key={item.id} aria-pressed={item.id === selected} className={item.id === selected ? "selected" : ""} onClick={() => setSelected(item.id)}><span><strong>{item.title}</strong><small>{item.id}</small></span><Badge tone={item.outcome === "Resolved" ? "green" : "amber"}>{item.outcome}</Badge></button>)}</div></Panel>
      <Panel title={trace.title} description={trace.request} action={<Badge tone={trace.outcome === "Resolved" ? "green" : "amber"}>{trace.action}</Badge>}>
        <ol className="trace-list" key={trace.id}>{trace.steps.map((step,index) => <li key={step.title}><span className={"trace-icon trace-" + step.state.toLowerCase()}>{step.state === "Passed" ? <Check size={15}/> : step.state === "Blocked" ? <ShieldAlert size={15}/> : <CircleMinus size={15}/>}</span><details open={index === 0 || index === trace.steps.length-1 || step.state === "Blocked"}><summary>{step.title}<small>{step.state}</small></summary><p>{step.detail}</p></details></li>)}</ol>
      </Panel>
    </div>
  </>;
}
