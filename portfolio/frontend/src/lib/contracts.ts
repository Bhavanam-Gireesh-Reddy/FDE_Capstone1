import { z } from "zod";
export const ticketInSchema = z.strictObject({ ticket_id: z.string(), text: z.string().min(1).max(2000) });
export const ticketOutSchema = z.object({
  request_id: z.string(), intent: z.string(), action: z.string(), reply: z.string(), needs_human: z.boolean(),
});
export type TicketIn = z.infer<typeof ticketInSchema>;
export type TicketOut = z.infer<typeof ticketOutSchema>;
export type OrderDetails = {
  id: string; state: "Shipped" | "Placed" | "Delivered";
  item: string; eta?: string; shipDate?: string; courier?: string; tracking?: string;
  refund?: { state: "Processing"; amount: number };
};
export type TicketResult = { response: TicketOut; trace?: string[]; confidence?: string; source?: string; order?: OrderDetails };
export interface TicketService {
  submit(ticket: TicketIn, signal?: AbortSignal): Promise<TicketResult>;
}
