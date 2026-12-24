import type { ReactNode } from "react";

export function PageHeading({title, description, action}: {title: string; description: string; action?: ReactNode}) {
  return <div className="page-head"><div><h1>{title}</h1><p>{description}</p></div>{action}</div>;
}
export function Panel({title, description, action, children, className = ""}: {title: string; description?: string; action?: ReactNode; children: ReactNode; className?: string}) {
  return <section className={"panel " + className}><div className="panel-head"><div><h2>{title}</h2>{description && <p>{description}</p>}</div>{action}</div>{children}</section>;
}
export function Badge({children, tone = "neutral"}: {children: ReactNode; tone?: "neutral" | "green" | "violet" | "amber"}) {
  return <span className={"badge badge-" + tone}>{children}</span>;
}
export function Metric({label, value, detail, icon}: {label: string; value: string; detail: string; icon: ReactNode}) {
  return <section className="metric panel"><div className="metric-top"><span>{label}</span><span className="metric-icon">{icon}</span></div><strong>{value}</strong><small>{detail}</small></section>;
}
