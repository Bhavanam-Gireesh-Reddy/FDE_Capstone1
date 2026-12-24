import { ticketInSchema, ticketOutSchema, type OrderDetails, type TicketIn, type TicketResult, type TicketService } from "./contracts";

export const examples = [
  { label: "Track an order", text: "Where is my order KRT-204801?" },
  { label: "Cancel an order", text: "Please cancel order KRT-204802." },
  { label: "Refund eligibility", text: "Is order KRT-204803 eligible for a refund?" },
  { label: "Track a refund", text: "What is the refund status for KRT-204804?" },
  { label: "Missing order ID", text: "Where is my order?" },
  { label: "Unknown order ID", text: "Track order KRT-999999." },
  { label: "Human escalation", text: "I need help with two charges on my account." },
];

const orders: Readonly<Record<string, OrderDetails>> = {
  "KRT-204801": { id: "KRT-204801", state: "Shipped", item: "Canvas weekender", eta: "May 22, 2026", shipDate: "May 18, 2026", courier: "Parcel North", tracking: "TRK-481260" },
  "KRT-204802": { id: "KRT-204802", state: "Placed", item: "Desk organizer" },
  "KRT-204803": { id: "KRT-204803", state: "Delivered", item: "Travel tumbler" },
  "KRT-204804": { id: "KRT-204804", state: "Delivered", item: "Wireless keyboard", refund: { state: "Processing", amount: 1499 } },
};

export function simulateTicket(payload: TicketIn, requestId: string): TicketResult {
  const input = ticketInSchema.parse(payload);
  const text = input.text.trim();
  if (!text) throw new Error("Enter a support request.");
  const action = /\bcancel\w*\b/i.test(text) ? "cancel_order" :
    /\brefund\b/i.test(text) ? (/status|track|where|progress/i.test(text) ? "track_refund" : "get_refund") :
    /\border\b|\btrack\w*\b|\bdelivery\b/i.test(text) ? "track_order" : "OTHER";
  const ids = [...new Set(text.toUpperCase().match(/\bKRT-\d{6}\b/g) ?? [])];
  const order = ids.length === 1 ? orders[ids[0]] : undefined;
  const respond = (final: string, reply: string, details?: OrderDetails): TicketResult => ({
    response: ticketOutSchema.parse({ request_id: requestId, intent: action, action: final, reply, needs_human: final === "ESCALATE" }),
    ...(details && { order: structuredClone(details) }),
  });
  if (action === "OTHER" || ids.length > 1) return respond("ESCALATE", "This request needs a support specialist. It has been marked for human review in this demo.");
  if (!ids.length) return respond("ASK_ORDER_ID", "Please share your order ID so I can check the right record. It starts with KRT-.");
  if (!order) return respond("ASK_ORDER_ID", "I couldn't find that order in the demo records. Check the order ID and try again.");
  if (action === "cancel_order") {
    if (!/^please cancel|^cancel|\bi (want|need) to cancel/i.test(text) || /\b(do not|don't|if|unless|might|never)\b/i.test(text)) {
      return respond("ESCALATE", "A support specialist should confirm what you want to do. No cancellation was made.", order);
    }
    if (order.state === "Placed") return respond("CANCEL_ORDER", "This demo order is eligible for cancellation. In this simulation, cancellation is shown as successful.", order);
    return respond("OFFER_RETURN", "The demo order has already progressed past cancellation. A return is the available option.", order);
  }
  if (action === "get_refund") {
    if (order.id === "KRT-204803") return respond("START_REFUND", "This demo order is eligible for a refund. Eligibility has been checked. No refund was initiated.", order);
    return respond("ESCALATE", "A support specialist needs to review refund eligibility for this order.", order);
  }
  if (action === "track_refund") return respond("SHARE_STATUS", order.refund ?
    "The demo refund is processing. No payout date is recorded." : "No refund is recorded for this demo order.", order);
  return respond("SHARE_STATUS", order.eta ?
    "Your demo order has shipped. Its estimated delivery is " + order.eta + "." :
    "The current demo order status is " + order.state.toLowerCase() + ".", order);
}

export const mockTicketService: TicketService = {
  async submit(ticket, signal) {
    const parsed = ticketInSchema.parse(ticket);
    await new Promise<void>((resolve, reject) => {
      if (signal?.aborted) { reject(signal.reason); return; }
      const abort = () => { clearTimeout(timer); reject(signal?.reason); };
      const timer = setTimeout(() => { signal?.removeEventListener("abort", abort); resolve(); }, 480);
      signal?.addEventListener("abort", abort, { once: true });
    });
    return simulateTicket(parsed, "demo-" + crypto.randomUUID().slice(0, 8));
  },
};
