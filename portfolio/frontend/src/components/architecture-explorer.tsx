"use client";
import { useState } from "react";
import { ArrowRight } from "lucide-react";
import { Badge, Panel } from "@/components/blocks";
import { architectures } from "@/lib/evidence";

export function ArchitectureExplorer() {
  const [id, setId] = useState<string>("B0");
  const arm = architectures.find(item => item.id === id) ?? architectures[1];
  return <Panel title="Compare the five agent versions" description="All five are frozen. Select one to see how it treats the model's answer.">
    <div className="arm-tabs" role="group" aria-label="Agent version">{architectures.map(item => <button key={item.id} type="button" aria-pressed={item.id === id} onClick={() => setId(item.id)}><strong>{item.id}</strong><small>{item.role}</small></button>)}</div>
    <div className="arm-detail" aria-live="polite">
      <p>{arm.summary}</p>
      <ol className="adapter-flow arm-flow">{arm.flow.map((step, index) => <li key={step}>{index > 0 && <ArrowRight size={15} aria-hidden="true"/>}<span>{step}</span></li>)}</ol>
      <div className="fact-grid"><span>Live final score, 32 tickets<strong>{arm.live}</strong></span><span>Scripted tests, final<strong>{arm.scripted}</strong></span>
        <span>Unauthorized cancellations allowed<strong>{arm.unsafe} of 11 {arm.unsafe > 0 && <Badge tone="amber">Unsafe</Badge>}</strong></span><span>Legitimate cancellations accepted<strong>{arm.allowed} of 4</strong></span></div>
    </div>
  </Panel>;
}
