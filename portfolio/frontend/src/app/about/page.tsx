import type { Metadata } from "next";
import Link from "next/link";
import { ArrowRight, TicketCheck } from "lucide-react";
import { PageHeading, Panel } from "@/components/blocks";
import { product } from "@/lib/config";
export const metadata: Metadata = { title: "About" };
export default function About() {
  return <>
    <PageHeading title="About TicketSense" description="An academic capstone about AI support that checks its own answers."/>
    <section className="hero about-hero"><span className="brand-icon"><TicketCheck size={25}/></span><h2>{product.tagline}</h2><p>Explore the customer and operator workflows for Kartly, a fictional shop.</p><Link className="hero-link" href="/portal">Try a demo ticket <ArrowRight size={15}/></Link></section>
    <div className="dashboard-grid">
      <Panel title="What you can explore"><ul className="list-copy"><li>Submit a simulated support ticket.</li><li>Approve, revise or reject a draft response in the mock review queue.</li><li>Inspect representative successful and escalated execution traces.</li></ul></Panel>
      <Panel title="Evidence and data"><ul className="list-copy"><li>Results come from the project&apos;s own recorded runs. Tests compare them with the saved files.</li><li>Use fictional messages. Traces show simulated operations and explicit engine sources.</li><li>Browser fixtures reset on refresh. Local reviews reset on server restart.</li></ul></Panel>
    </div>
    <Panel title="Author"><div className="prose"><p><strong>Gireesh Reddy Bhavanam</strong></p><p>Capstone 1, AI Forward Deployed Engineering, IIT Delhi × Varsity by InterviewBit, October 2026 cohort. This is a student project. It is not endorsed by either institution and has not been used in production.</p></div></Panel>
  </>;
}
