"use client";
import { useState } from "react";
import { evaluations } from "@/lib/local-api";
import { Button } from "@/components/ui/button";
import { Panel } from "@/components/blocks";

export function RecordedMetrics(){
  const [message,setMessage]=useState("The pages show saved results. This button reads the same numbers from the local service.");
  const [busy,setBusy]=useState(false);
  async function load(){
    setBusy(true);
    try{
      const m=await evaluations();
      setMessage([
        m.classifier+" TEST "+(100*m.accuracy).toFixed(2)+"%",
        "First agent run "+100*m.original+"%",
        "Same-set retest "+100*m.revised+"%",
        "API "+m.api.join("/"),
        "Same-corpus SVM "+m.svm,
        "Paired LLM "+m.paired,
      ].join(" · "));
    }catch{setMessage("Local results unavailable. The saved results on this page still apply.");}
    finally{setBusy(false);}
  }
  return <Panel title="Check against the local service" description="Optional. Recorded results only. It never runs a new evaluation."
    action={<Button disabled={busy} onClick={load}>Load local results</Button>}>
    <p className="list-copy" role="status">{message}</p>
  </Panel>;
}
