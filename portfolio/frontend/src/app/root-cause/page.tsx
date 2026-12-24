import type { Metadata } from "next";
import { PageHeading, Panel } from "@/components/blocks";
import { Evidence, RankBars } from "@/components/evidence";
import { ablation, flaggedReplies, literalFailures } from "@/lib/evidence";
export const metadata: Metadata = { title: "Root Cause Analysis" };
export default function RootCause() {
  return <>
    <PageHeading title="Root cause analysis" description="Why the selected agent scores 26 of 32 (81.25%), and why the assignment's own rule gives 24 (75%)."/>
    <Panel title="The short answer"><div className="prose">
      <p><strong>Two tickets explain the whole gain.</strong> On A09 and A10 the model cancelled the order correctly, then labelled the result as a status update. B0 saw the successful cancellation and corrected the label.</p>
      <p><strong>The change was safe, but it breaks a rule.</strong> Both customers clearly asked to cancel. Task 8a says a flagged reply must go to a person, not be corrected.</p>
      <p><strong>It is weak evidence.</strong> Two tickets out of 32 could easily be chance.</p>
    </div></Panel>
    <div className="dashboard-grid lower-grid">
      <Panel title="Same answers, four sets of rules" description="Correct actions of 32. All bars use the same saved answers.">
        <RankBars max={32} unit="/32" rows={ablation}/>
        <p className="panel-note">B0&apos;s strict checks would have cost 16 correct answers. Rebuilding the replies wins those back.</p>
      </Panel>
      <Panel title="The eight misses under the literal rule" description="All eight were already wrong before any checking" action={<Evidence kind="counterfactual"/>}>
        <RankBars max={8} rows={literalFailures}/>
      </Panel>
    </div>
    <div className="dashboard-grid lower-grid">
      <Panel title="The 18 replies B0 flagged" description="What each warning really was" action={<Evidence kind="replay"/>}>
        <RankBars max={18} rows={flaggedReplies}/>
        <p className="panel-note">All 18 were rebuilt and returned. None ended in escalation.</p>
      </Panel>
      <Panel title="The mistake the official checker missed" description="Ticket A26"><div className="prose">
        <p>The model said a refund was <strong>credited</strong> on 2026-11-28. That is the date the refund <strong>started</strong>. No tool returned a credit date.</p>
        <p>The official check only asks whether a date appears somewhere in the order, so it passed. B0&apos;s rebuilt reply uses the right label.</p>
        <p><strong>Lesson:</strong> a real value in the wrong place is still a false statement.</p>
      </div></Panel>
    </div>
    <Panel title="What this teaches"><ul className="list-copy">
      <li>Check the final label against what the tools did before accepting the answer.</li>
      <li>Keep &quot;this contradicts the data&quot; apart from &quot;I could not read this wording&quot;. A1 treated both as failures and blocked 19 correct actions.</li>
      <li>Score raw and corrected results separately. Otherwise a repair looks like better model judgement.</li>
      <li>Read the failures. The score alone hid the A26 mistake and the 15 false alarms.</li>
    </ul></Panel>
  </>;
}
