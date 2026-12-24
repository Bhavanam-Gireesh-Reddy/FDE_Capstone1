export type ReviewStatus = "Pending" | "Approved" | "Revised" | "Rejected";
export interface ReviewTicket {
  id: string; intent: string; reason: string; request: string; proposed: string;
  findings: string[]; observation: Record<string, string>; status: ReviewStatus;
}
export const reviewFixtures: readonly ReviewTicket[] = [
  { id: "REV-101", intent: "Cancellation", reason: "Authorization incomplete", request: "I might want to cancel order KRT-204802.",
    proposed: "Please confirm whether you want to cancel order KRT-204802. No changes were made.",
    findings: ["Conditional wording is insufficient to authorize cancellation."], observation: {order_id:"KRT-204802",status:"Placed",mutation:"None"}, status:"Pending" },
  { id:"REV-102", intent:"Refund", reason:"Missing receipt", request:"Has the refund for KRT-204804 been paid?",
    proposed:"The refund is processing. There is no confirmation of a payout.", findings:["No receipt establishes completed payment."],
    observation:{order_id:"KRT-204804",refund_status:"Processing",payout_receipt:"Unavailable"}, status:"Pending" },
  { id:"REV-103", intent:"Billing", reason:"Outside automatic routing", request:"My card was charged twice.",
    proposed:"A support specialist will review the duplicate charge.", findings:["Billing investigation requires human review."],
    observation:{routing:"Human review",tool_dispatch:"None"}, status:"Pending" },
  { id:"REV-104", intent:"Tracking", reason:"Unverified delivery claim", request:"Did KRT-204801 arrive?",
    proposed:"The order is shipped. A delivery confirmation has not been recorded.", findings:["Delivery ETA and actual delivery are separate fields."],
    observation:{order_id:"KRT-204801",status:"Shipped",delivery_date:"Unavailable"}, status:"Approved" },
  { id:"REV-105", intent:"Refund", reason:"Date used with the wrong meaning", request:"When was my money returned for KRT-204804?",
    proposed:"Your refund was credited on 2026-05-20.", findings:["2026-05-20 is when the refund started. No credit date is recorded."],
    observation:{order_id:"KRT-204804",refund_status:"Processing",initiated_on:"2026-05-20",credited_on:"Unavailable"}, status:"Pending" },
];
export function filterTickets(tickets: readonly ReviewTicket[], query: string, status: "All" | ReviewStatus) {
  const keyword = query.trim().toLowerCase();
  return tickets.filter(ticket => (status === "All" || ticket.status === status) &&
    [ticket.id, ticket.intent, ticket.reason, ticket.request].some(value => value.toLowerCase().includes(keyword)));
}
export function decide(tickets: readonly ReviewTicket[], id: string, status: Exclude<ReviewStatus, "Pending">, revision: string) {
  return tickets.map(ticket => ticket.id === id ? {...ticket, status, proposed: status === "Revised" ? revision.trim() : ticket.proposed} : ticket);
}
