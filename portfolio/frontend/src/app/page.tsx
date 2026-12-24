import Link from "next/link";
import { ArrowRight, BarChart3, CheckCircle2, Cpu, DollarSign, ShieldCheck, Target, TicketCheck, TrendingUp, Workflow } from "lucide-react";
import { AgentChart } from "@/components/agent-chart";
import { Badge, Metric, PageHeading, Panel } from "@/components/blocks";
import { buttonVariants } from "@/components/ui/button";
import { CategoryChart } from "@/components/category-chart";
import { Evidence } from "@/components/evidence";
import { costs, limitations, measured } from "@/lib/evidence";

export default function Overview() {
  const {small, large, firstAgent, revised, api} = measured;
  return <>
    <PageHeading title="Operations overview" description={"Final TicketSense V1 results. Recorded " + measured.asOf + "."} action={<Link href="/evaluations" className={buttonVariants({variant:"outline"})}><BarChart3 size={16}/> Evaluation lab <ArrowRight size={15}/></Link>}/>
    <section className="hero">
      <div className="hero-main"><span className="hero-label"><span/> AI SUPPORT OPERATIONS</span>
        <h2>Intelligent support.<br/><em>Verified resolution.</em></h2>
        <p>An AI order desk for Kartly, a fictional shop. It labels each message, handles four routine requests and sends the rest to a person.</p>
        <Link href="/portal" className="hero-link">Open customer portal <ArrowRight size={15}/></Link>
      </div>
      <div className="hero-pipeline" aria-label="TicketSense workflow">
        <div className="pipeline-caption"><Workflow size={15}/> VERIFIED WORKFLOW</div>
        <div className="pipeline-steps">
          {[{icon:TicketCheck,label:"Classify"}, {icon:Cpu,label:"Resolve"}, {icon:ShieldCheck,label:"Verify"}].map(({icon:Icon,label}) => <div className="pipeline-step" key={label}><span><Icon size={23}/></span><strong>{label}</strong></div>)}
        </div>
        <div className="pipeline-foot"><CheckCircle2 size={15}/> Uncertain cases go to a person</div>
      </div>
    </section>
    <div className="section-label"><h2>Final results</h2><Evidence kind="live"/></div>
    <div className="metrics">
      <Metric label="Intent accuracy" value={small.accuracy + "%"} detail={small.score + " unseen tickets. Target 85%, missed"} icon={<Target size={17}/>}/>
      <Metric label="Agent, first official run" value={firstAgent.accuracy + "%"} detail={firstAgent.score + ". Target 80%, missed"} icon={<TrendingUp size={17}/>}/>
      <Metric label="Agent, selected version" value={revised.accuracy + "%"} detail={revised.score + ". Second attempt, same tickets"} icon={<ShieldCheck size={17}/>}/>
      <Metric label="Classifier cost per 1,000" value={"$" + small.cost.toFixed(3)} detail="At list price, from test averages" icon={<DollarSign size={17}/>}/>
    </div>
    <div className="dashboard-grid lower-grid">
      <Panel title="Agent versions compared" description="Correct actions on the same 32 tickets" action={<Evidence kind="live"/>}>
        <AgentChart/>
        <p className="panel-note">B0 was selected. Its checker repairs replies, while A0 and A1 escalate them. <Link href="/root-cause"><u>See why that matters</u></Link>.</p>
      </Panel>
      <Panel title="Intent accuracy by category" description="GPT-OSS 20B on 60 unseen tickets" action={<Badge tone="violet">v1-zero</Badge>}>
        <CategoryChart/><div className="chart-legend"><span><i/> Accuracy</span> <span><span className="legend-dash"/> 85% target</span></div>
      </Panel>
    </div>
    <div className="dashboard-grid lower-grid">
      <Panel title="Model comparison" description="Same prompt, same 60 tickets">
        <div className="table-scroll"><table><thead><tr><th>Model</th><th>Correct</th><th>P95 latency</th><th>Cost / 1,000</th></tr></thead><tbody>
          <tr><td>GPT-OSS 20B <Badge tone="green">Chosen</Badge></td><td>{small.score}</td><td>{small.p95} ms</td><td>${small.cost}</td></tr>
          <tr><td>GPT-OSS 120B</td><td>{large.score}</td><td>1,347.7 ms</td><td>${large.cost}</td></tr>
        </tbody></table></div>
        <p className="panel-note" style={{paddingTop:12}}>Accuracy tied, so the lower cost decided.</p>
      </Panel>
      <Panel title="Whole project" description="Every live model request, December 15 to 23">
        <div className="fact-grid"><span>Requests<strong>{costs.attempts}</strong></span><span>Known tokens<strong>{costs.tokens.toLocaleString("en-US")}</strong></span><span>Value at list price<strong>${costs.usd.toFixed(3)}</strong></span><span>API tests, B0<strong>{api.b0}</strong></span><span>Official policy violations<strong>{firstAgent.violations}</strong></span></div>
        <Link className="text-link" href="/costs">View cost and latency <ArrowRight size={14}/></Link>
      </Panel>
    </div>
    <Panel title="Read these results with care"><ul className="list-copy">{limitations.map(item => <li key={item}>{item}</li>)}</ul></Panel>
  </>;
}
