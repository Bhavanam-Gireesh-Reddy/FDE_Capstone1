import assert from "node:assert/strict";
import { test } from "node:test";
import { ticketInSchema, ticketOutSchema } from "../src/lib/contracts";
import { examples, mockTicketService, simulateTicket } from "../src/lib/mock-service";
import { decide, filterTickets, reviewFixtures } from "../src/lib/review";
import { measured } from "../src/lib/evidence";

test("matches frozen ticket contract boundaries", () => {
  assert.equal(ticketInSchema.safeParse({ticket_id:"x",text:""}).success, false);
  assert.equal(ticketInSchema.safeParse({ticket_id:"x",text:"x".repeat(2001)}).success, false);
  assert.equal(ticketInSchema.safeParse({ticket_id:"x",text:"x",extra:0}).success, false);
  assert.equal(ticketInSchema.safeParse({ticket_id:"x",text:"x".repeat(2000)}).success, true);
});
test("covers every portal example with the expected output action", () => {
  const expected = ["SHARE_STATUS","CANCEL_ORDER","START_REFUND","SHARE_STATUS","ASK_ORDER_ID","ASK_ORDER_ID","ESCALATE"];
  examples.forEach((example, index) => {
    const result = simulateTicket({ticket_id:"t",text:example.text},"req");
    assert.equal(ticketOutSchema.parse(result.response).action,expected[index]);
    assert.equal(result.response.needs_human,index === 6);
  });
});
test("simulation keeps records isolated and blocks ambiguous cancellation", () => {
  const a = simulateTicket({ticket_id:"t",text:"Please cancel order KRT-204802."},"r");
  assert.ok(a.order);
  a.order.state = "Delivered";
  assert.equal(simulateTicket({ticket_id:"t",text:"Track order KRT-204802."},"r").order?.state,"Placed");
  assert.equal(simulateTicket({ticket_id:"t",text:"Please cancel order KRT-204802 if possible."},"r").response.action,"ESCALATE");
});
test("mock request can be aborted", async () => {
  const c = new AbortController();
  const request = mockTicketService.submit({ticket_id:"t",text:"Track order KRT-204801"},c.signal);
  c.abort();
  await assert.rejects(request);
});
test("review search, filtering and decisions are local immutable updates", () => {
  assert.equal(filterTickets(reviewFixtures,"receipt","Pending").length,1);
  let state = decide(reviewFixtures,"REV-102","Revised","  Revised wording  ");
  assert.equal(filterTickets(state,"","Revised")[0].proposed,"Revised wording");
  state = decide(state,"REV-102","Approved","");
  assert.equal(filterTickets(state,"REV-102","Approved").length,1);
  state = decide(state,"REV-102","Rejected","");
  assert.equal(filterTickets(state,"","Rejected").length,1);
  assert.equal(reviewFixtures[1].status,"Pending");
});
test("measured data keeps audit, replay, and retest distinct", () => {
  assert.equal(measured.firstAgent.score,"11/32");
  assert.equal(measured.offline.score,"26/32");
  assert.equal(measured.revised.score,"26/32");
  assert.equal(measured.small.score,"50/60");
});
