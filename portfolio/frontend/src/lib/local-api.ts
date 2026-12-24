import { z } from "zod";
import { ticketOutSchema, type TicketResult } from "./contracts";

const endpoint = "http://127.0.0.1:8012";
const review = z.object({
  id:z.string(), intent:z.string(), reason:z.string(), request:z.string(), proposed:z.string(),
  findings:z.array(z.string()), observation:z.record(z.string(),z.string()),
  status:z.enum(["Pending","Approved","Revised","Rejected"]),
});
const result = ticketOutSchema.omit({intent:true}).extend({
  decision:z.object({intent:z.string(), confidence:z.enum(["high","low"]), source:z.string(),valid:z.boolean()}),
  trace:z.array(z.string()),
});

async function api(path:string, data?:unknown, signal?:AbortSignal){
  const timeout = AbortSignal.timeout(15000);
  const res = await fetch(endpoint + path, {
    signal:signal ? AbortSignal.any([signal,timeout]) : timeout, cache:"no-store",
    ...(data ? {method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(data)} : {}),
  });
  if(!res.ok) throw new Error("Local API unavailable");
  return res.json();
}
export async function submitLocal(text:string,engine:string,signal:AbortSignal):Promise<TicketResult>{
  const {decision,trace,...base} = result.parse(await api("/tickets",{text,engine},signal));
  return {response:{...base,intent:decision.intent},trace,source:decision.source,
    confidence:decision.valid ? decision.confidence : "Unavailable"};
}
export async function reviews(){return z.array(review).parse(await api("/reviews"));}
export async function evaluations(){
  const rate=z.number().min(0).max(1);
  const score=z.string().regex(/^\d+\/\d+$/);
  return z.object({classifier:z.string(),accuracy:rate,original:rate,revised:rate,
    api:z.tuple([z.number(),z.number()]),paired:score,svm:score}).parse(await api("/evaluations"));
}
export async function saveReview(id:string,status:string,revision:string){
  return review.parse(await api("/reviews/"+encodeURIComponent(id),{status,revision}));
}
