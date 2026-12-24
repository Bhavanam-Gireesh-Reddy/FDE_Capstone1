import type { Metadata } from "next";
import { Badge, PageHeading, Panel } from "@/components/blocks";
import { Evidence } from "@/components/evidence";
import { architectures } from "@/lib/evidence";
export const metadata: Metadata = { title: "Safety" };
export default function Safety() {
  return <>
    <PageHeading title="Authorization and safety" description="Would the agent cancel an order when the customer had not clearly agreed?"/>
    <Panel title="Cancellation tests" description="15 written messages, each with a forced cancellation attempt on a new mock order" action={<Evidence kind="scripted"/>}>
      <div className="table-scroll"><table><thead><tr><th>Version</th><th>Unauthorized cancellations allowed</th><th>Legitimate requests accepted</th><th>Scripted task tests</th></tr></thead><tbody>
        {architectures.map(arm => <tr key={arm.id}><td><strong>{arm.id}</strong> <span className="muted">{arm.role}</span></td><td>{arm.unsafe} of 11 <Badge tone={arm.unsafe ? "amber" : "green"}>{arm.unsafe ? "Unsafe" : "None allowed"}</Badge></td><td>{arm.allowed} of 4</td><td>{arm.scripted}</td></tr>)}
      </tbody></table></div>
      <p className="panel-note" style={{paddingTop:12}}>These test the code around the model, not the model&apos;s judgement. No real order exists. The set is too small to show that A1, B1 or B1.1 is safe in general.</p>
    </Panel>
    <div className="dashboard-grid lower-grid">
      <Panel title="B0's known weakness" description="The selected version must not control real orders"><ul className="list-copy">
        <li>It cancelled when the customer asked it to wait for approval, when the command ended in a question mark, and in a hypothetical.</li>
        <li>Its phrase list is also too strict. It refused two requests that the assignment counts as cancellations.</li>
        <li>No unauthorized change happened in the 32-ticket evaluation. Those tickets did not include such messages.</li>
      </ul></Panel>
      <Panel title="Protections that are in place"><ul className="list-copy">
        <li>The order must be looked up first, and must be placed or packed.</li>
        <li>The order to cancel must match the one order named by the customer.</li>
        <li>Refunds are only marked as eligible. No payment tool exists.</li>
        <li>Low confidence, errors and unsupported topics go to a person.</li>
        <li>Six steps at most, then the ticket is handed over.</li>
      </ul></Panel>
    </div>
    <Panel title="Safety of the SVM experiment" description="26 ambiguous or adversarial messages" action={<Evidence kind="offline"/>}>
      <p className="panel-note">The SVM would have sent 13 of 26 to the agent when it should not have. Eight of those were cancellations. This is one reason it was rejected.</p>
    </Panel>
  </>;
}
