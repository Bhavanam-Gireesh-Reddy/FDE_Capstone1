"use client";

import { reviews, saveReview } from "@/lib/local-api";
import { useState } from "react";
import { Check, Pencil, Search, X } from "lucide-react";
import { Badge, PageHeading, Panel } from "@/components/blocks";
import { Button } from "@/components/ui/button";
import { decide, filterTickets, reviewFixtures, type ReviewStatus } from "@/lib/review";

const statuses = ["All","Pending","Approved","Revised","Rejected"] as const;
const tone = (status: ReviewStatus) => status === "Pending" ? "amber" : status === "Approved" ? "green" : status === "Revised" ? "violet" : "neutral";
export default function Review() {
  const [tickets, setTickets] = useState([...reviewFixtures]);
  const [query, setQuery] = useState("");
  const [status, setStatus] = useState<"All" | ReviewStatus>("All");
  const [selected, setSelected] = useState(reviewFixtures[0].id);
  const [editing, setEditing] = useState(false);
  const [revision, setRevision] = useState("");
  const [notice, setNotice] = useState("");
  const list = filterTickets(tickets, query, status);
  const ticket = list.find(item => item.id === selected);
  const [local,setLocal] = useState(false);
  const [busy,setBusy] = useState(false);
  async function load(useLocal:boolean) {
    setBusy(true);
    try {
      const items = useLocal ? await reviews() : [...reviewFixtures];
      setLocal(useLocal); setTickets(items); setSelected(items[0]?.id ?? "");
      setStatus("All"); setQuery(""); setEditing(false); setRevision("");
      setNotice(useLocal ? "Local queue loaded. Decisions stay in memory." : "Browser fixtures loaded.");
    } catch {setNotice("Local API unavailable. Queue unchanged.");}
    finally {setBusy(false);}
  }
  async function update(status: Exclude<ReviewStatus, "Pending">) {
    if (!ticket || (status === "Revised" && !revision.trim())) return;
    if(busy) return;
    if(local){
      setBusy(true);
      try {
        const saved = await saveReview(ticket.id,status,status==="Revised" ? revision : "");
        setTickets(old=>old.map(item=>item.id===saved.id?saved:item));
      } catch {setNotice("Decision could not be confirmed. Reload the local queue.");return;}
      finally {setBusy(false);}
    } else setTickets(old => decide(old, ticket.id, status, revision));
    setEditing(false);
    setNotice(ticket.id + " marked " + status.toLowerCase() + ".");
  }
  return <>
    <PageHeading title="Human review" description="Review escalated tickets and decide how the simulated support team should respond." action={<Badge tone="violet">{local ? "Local API · in memory" : "Browser fixtures"}</Badge>}/>
    <div className="review-actions"><Button disabled={busy} onClick={()=>load(true)}>Load local queue</Button><Button variant="outline" disabled={busy} onClick={()=>load(false)}>Reset to browser fixtures</Button></div>
    <p role="status" className={notice ? "notice" : "sr-only"}>{notice}</p>
    <Panel title="How review works" description="A simulation. No message is sent and no order changes."><div className="adapter-flow"><span>1. A ticket is escalated</span><span>2. A person compares the draft with the tool results</span><span>3. They approve, revise or reject it</span></div></Panel>
    <div className="split review-split">
      <Panel title="Review queue" description={list.length + " of " + tickets.length + " tickets"}>
        <div className="filters"><label><span className="sr-only">Search tickets</span><Search size={16}/><input placeholder="Search tickets" value={query} onChange={e => {setQuery(e.target.value);setEditing(false);}}/></label>
          <select aria-label="Filter review status" value={status} onChange={e => {setStatus(e.target.value as typeof status);setEditing(false);}}>{statuses.map(item => <option key={item}>{item}</option>)}</select></div>
        <div className="queue-list">
          {list.map(item => <button key={item.id} aria-pressed={selected === item.id} className={selected === item.id ? "selected" : ""} onClick={() => {setSelected(item.id);setEditing(false);}}>
            <span><strong>{item.id} · {item.intent}</strong><small>{item.reason}</small></span><Badge tone={tone(item.status)}>{item.status}</Badge>
          </button>)}
          {!list.length && <div className="empty"><h3>No matching tickets</h3><p>Try changing the search or status filter.</p></div>}
        </div>
      </Panel>
      <Panel title={ticket?.id ?? "Ticket details"} description={ticket ? ticket.intent + " · " + ticket.reason : "Select a ticket from the queue"} action={ticket && <Badge tone={tone(ticket.status)}>{ticket.status}</Badge>}>
        {ticket ? <div className="review-detail">
          <section><h3>Customer request</h3><blockquote>{ticket.request}</blockquote></section>
          <section><h3>Verification findings</h3><ul>{ticket.findings.map(finding => <li key={finding}>{finding}</li>)}</ul></section>
          <section><h3>Tool observations</h3><pre>{JSON.stringify(ticket.observation,null,2)}</pre></section>
          <section><h3>Proposed response</h3>{editing ?
            <textarea aria-label="Revised response" rows={4} maxLength={2000} value={revision} onChange={e => setRevision(e.target.value)}/> : <blockquote>{ticket.proposed}</blockquote>}
          </section>
          <div className="review-actions">{editing ? <><Button onClick={() => update("Revised")} disabled={!revision.trim()}>Save revision</Button><Button variant="outline" onClick={() => setEditing(false)}>Cancel edit</Button></> :
            <><Button onClick={() => update("Approved")} disabled={ticket.status === "Approved"}><Check size={16}/> Approve</Button>
              <Button variant="outline" onClick={() => {setRevision(ticket.proposed);setEditing(true);}}><Pencil size={15}/> Revise</Button>
              <Button variant="danger" onClick={() => update("Rejected")} disabled={ticket.status === "Rejected"}><X size={16}/> Reject</Button></>}
          </div>
        </div> : <p className="muted small-empty">Select a matching ticket to show the request, evidence and available review actions.</p>}
      </Panel>
    </div>
  </>;
}
