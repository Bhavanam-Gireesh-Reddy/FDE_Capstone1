"use client";

import { useRef, useState, type FormEvent } from "react";
import { ArrowUpRight, Bot, Send, Trash2, User, UserRoundCheck } from "lucide-react";
import { Badge, PageHeading, Panel } from "@/components/blocks";
import { Button } from "@/components/ui/button";
import { examples, mockTicketService } from "@/lib/mock-service";
import { submitLocal } from "@/lib/local-api";
import type { TicketResult } from "@/lib/contracts";

type Message = { id: string; text: string; speaker: "customer" | "assistant"; result?: TicketResult };

export default function Portal() {
  const [engine,setEngine] = useState("demo");
  const [text, setText] = useState("");
  const [messages, setMessages] = useState<Message[]>([]);
  const [pending, setPending] = useState(false);
  const [error, setError] = useState("");
  const pendingRequest = useRef<AbortController | null>(null);
  const input = useRef<HTMLTextAreaElement>(null);
  const latest = messages.findLast(message => message.result)?.result;
  async function submit(event: FormEvent) {
    event.preventDefault();
    const request = text.trim();
    if (!request || pendingRequest.current) return;
    const id = crypto.randomUUID();
    const controller = new AbortController();
    pendingRequest.current = controller;
    setText(""); setError(""); setPending(true);
    setMessages(old => [...old, {id, text: request, speaker: "customer"}]);
    try {
      const result = engine !== "demo" ? await submitLocal(request,engine,controller.signal) : await mockTicketService.submit({ticket_id: id, text: request}, controller.signal);
      if (!controller.signal.aborted) setMessages(old => [...old, { id: result.response.request_id, text: result.response.reply, result, speaker: "assistant" }]);
    } catch {
      if (!controller.signal.aborted) {
        setError("Ticket could not be confirmed. Check the local service and review queue before retrying.");
        setText(request);
      }
    } finally {
      if (pendingRequest.current === controller) {
        pendingRequest.current = null;
        setPending(false);
      }
    }
  }
  function clear() {
    pendingRequest.current?.abort();
    pendingRequest.current = null;
    setPending(false); setMessages([]); setText(""); setError("");
    input.current?.focus();
  }
  return <>
    <PageHeading title="Customer portal" description="Use fictional details only. Orders are simulated and the local service has no live provider access."/>
    <div className="split">
      <Panel title="Support conversation" description="No payments or order changes" action={<Button variant="outline" size="sm" onClick={clear} disabled={!messages.length && !text}><Trash2 size={15}/> Clear conversation</Button>}>
        <div className="conversation" role="log" aria-label="Support conversation" aria-live="polite">
          {!messages.length && <div className="empty conversation-empty"><span className="metric-icon"><Bot size={23}/></span><h3>How can we help?</h3><p>Ask about an order or select a demo scenario.</p></div>}
          {messages.map(message => <div className={"bubble-row " + message.speaker} key={message.id}>
            <span className="bubble-icon">{message.speaker === "customer" ? <User size={17}/> : <Bot size={17}/>}</span>
            <div className="bubble"><strong>{message.speaker === "customer" ? "You" : "TicketSense"}</strong><p>{message.text}</p>
              {message.result?.response.needs_human && <Badge tone="amber"><UserRoundCheck size={13}/> Human review</Badge>}
            </div>
          </div>)}
          {pending && <div className="pending-state" role="status"><span className="spinner"/> Preparing a demo response…</div>}
        </div>
        <form className="composer" onSubmit={submit}>
          <label htmlFor="engine">Classification engine</label>
          <select id="engine" disabled={pending} value={engine} onChange={e=>setEngine(e.target.value)}>
            <option value="demo">Browser simulation</option><option value="llm">Original SMALL · cached only</option>
            <option value="svm">Experimental SVM · offline</option><option value="hybrid">Agreement gate · cache + offline</option>
          </select>
          {engine !== "demo" && <small>Local API required. Confidence is a policy flag, not a probability. Only simulated tracking can resolve automatically.</small>}
          <label htmlFor="ticket-message">Your support request</label>
          <textarea id="ticket-message" rows={3} ref={input} maxLength={2000} value={text} onChange={e => setText(e.target.value)} placeholder="For example, where is order KRT-204801?" required/>
          {error && <p role="alert" className="form-error">{error}</p>}
          <div className="form-actions"><small>{text.length}/2,000</small><Button type="submit" disabled={pending || !text.trim()}><Send size={15}/> Submit ticket</Button></div>
        </form>
      </Panel>
      <div className="stack">
        <Panel title="Try a scenario" description="Simulated orders and responses">
          <div className="scenario-list">{(engine==="llm" || engine==="hybrid") && <button onClick={()=>setText("Where is my order KRT-135753? Please track it.")}>Approved cached example<ArrowUpRight size={16}/></button>}{examples.map(example => <button key={example.label} onClick={() => { setText(example.text); input.current?.focus(); }}>{example.label}<ArrowUpRight size={16}/></button>)}</div>
        </Panel>
        <Panel title="Response details" description="Latest submission">
          {!latest ? <p className="muted small-empty">Details appear after you submit a request.</p> :
            <dl className="detail-list"><dt>Request ID</dt><dd>{latest.response.request_id}</dd><dt>Intent</dt><dd>{latest.response.intent}</dd>
              <dt>Evidence</dt><dd>{latest.source ?? "Browser simulation"}</dd><dt>Confidence</dt><dd>{latest.confidence ?? "Unscored"}</dd>
              {latest.trace && <><dt>Execution trace</dt><dd>{latest.trace.map(step=><div key={step}>{step}</div>)}</dd></>}
              <dt>Action</dt><dd>{latest.response.action}</dd><dt>Response status</dt><dd>{latest.response.needs_human ? <Badge tone="amber">Human review</Badge> : <Badge tone="green">Delivered in demo</Badge>}</dd>
              {latest.order && <><dt>Order</dt><dd>{latest.order.id}</dd><dt>Item</dt><dd>{latest.order.item}</dd><dt>Recorded status</dt><dd>{latest.order.state}</dd>
                {latest.order.eta && <><dt>Delivery ETA</dt><dd>{latest.order.eta}</dd></>}
                {latest.order.tracking && <><dt>Tracking</dt><dd>{latest.order.tracking}</dd></>}
                {latest.order.refund && <><dt>Refund</dt><dd>{latest.order.refund.state} · ₹{latest.order.refund.amount.toLocaleString("en-IN")}</dd></>}
              </>}
            </dl>}
        </Panel>
      </div>
    </div>
  </>;
}
