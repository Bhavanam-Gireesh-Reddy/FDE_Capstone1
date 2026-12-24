import type { Metadata } from "next";
import Link from "next/link";
import { ArrowRight } from "lucide-react";
import { Badge, PageHeading, Panel } from "@/components/blocks";
import { limitations } from "@/lib/evidence";
export const metadata: Metadata = { title: "Case Study" };
export default function CaseStudy() {
  return <>
    <PageHeading title="Engineering case study" description="The problem, the decisions and what the results changed."/>
    <Panel title="The problem"><div className="prose">
      <p>Kartly, a fictional shop, receives order messages that are mostly routine: where is my order, please cancel it, can I have a refund. The assignment sets the volume at 5,000 messages a day. That is a scenario, not traffic this project handled.</p>
      <p>The difficult part is not writing a reply. It is never promising something the shop&apos;s records do not support, and knowing when to hand over to a person.</p>
    </div></Panel>
    <Panel title="Decisions and results"><div className="table-scroll"><table className="wrap-table"><thead><tr><th>Decision</th><th>Reason</th><th>Result</th></tr></thead><tbody>
      <tr><td>Use the shortest prompt</td><td>Three prompts tied on development tickets</td><td>50/60 on unseen tickets. One short of the target</td></tr>
      <tr><td>Use the smaller model to classify</td><td>Both models tied, at about half the cost</td><td>$0.091 per 1,000 tickets</td></tr>
      <tr><td>Check every reply against tool results</td><td>A confident reply can still be false</td><td>The first checker rejected 13 correct actions. 11/32</td></tr>
      <tr><td>Rebuild replies from tool results (B0)</td><td>Most rejections were about wording</td><td>26/32 on the same tickets, and a departure from the task</td></tr>
      <tr><td>Test a stricter version live (A1)</td><td>It follows the task&apos;s rule and blocked every unsafe probe</td><td>7/32. Safe, but it blocked too much</td></tr>
      <tr><td>Reject the SVM classifier</td><td>A perfect score on familiar data needed a harder test</td><td>46/130 on new wording</td></tr>
    </tbody></table></div></Panel>
    <div className="dashboard-grid lower-grid">
      <Panel title="Lessons"><ul className="list-copy">
        <li>A checker needs its own evaluation. False alarms cost more than model errors here.</li>
        <li>Check permission before an action. A later check cannot undo a cancellation.</li>
        <li>Test on data that differs from the training data before trusting a score.</li>
        <li>After studying a test set, write a new one.</li>
        <li>Record usage for each request. It made the cost total and every replay possible.</li>
      </ul></Panel>
      <Panel title="Known limits"><ul className="list-copy">{limitations.map(item => <li key={item}>{item}</li>)}</ul></Panel>
    </div>
    <Panel title="Roadmap" description="Proposals only. None of this is built." action={<Badge>Not implemented</Badge>}><ul className="list-copy">
      <li>Return the gate to the plain rule, and let the model fix a contradiction before the gate.</li>
      <li>Check each date and amount against the field it describes.</li>
      <li>Judge consent by meaning, and ask a person when it is unclear.</li>
      <li>Measure any new version on new tickets, with the pass mark fixed in advance.</li>
      <li>Then add sign-in, a lasting review queue, monitoring and load tests, before any real order is touched.</li>
    </ul><Link className="text-link" href="/root-cause">Read the root cause analysis <ArrowRight size={14}/></Link></Panel>
  </>;
}
