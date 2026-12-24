"use client";

import { useEffect, useState, type ReactNode } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Activity, BarChart3, BookOpen, ChevronDown, ChevronRight, ChevronsLeft, CircleHelp, Coins, FlaskConical, GitBranch, Headphones, LayoutDashboard, Menu, Moon, SearchCheck, ShieldAlert, ShieldCheck, Sun, TicketCheck, Workflow, X } from "lucide-react";
import { product } from "@/lib/config";

const sections = [
  { title: "Workspace", items: [
    { label: "Overview", href: "/", icon: LayoutDashboard },
    { label: "Customer Portal", href: "/portal", icon: Headphones },
    { label: "Human Review", href: "/review", icon: ShieldCheck },
    { label: "Agent Explorer", href: "/explorer", icon: Workflow },
  ] },
  { title: "Insights", items: [
    { label: "Evaluation Lab", href: "/evaluations", icon: FlaskConical },
    { label: "Root Causes", href: "/root-cause", icon: SearchCheck },
    { label: "Safety", href: "/safety", icon: ShieldAlert },
    { label: "Cost and Latency", href: "/costs", icon: Coins },
    { label: "System Health", href: "/health", icon: Activity },
  ] },
  { title: "Resources", items: [
    { label: "Case Study", href: "/case-study", icon: BookOpen },
    { label: "Architecture", href: "/architecture", icon: GitBranch },
    { label: "About", href: "/about", icon: CircleHelp },
  ] },
];

export function Shell({children}: {children: ReactNode}) {
  const path = usePathname();
  const [collapsed, setCollapsed] = useState(false);
  const [openPath, setOpenPath] = useState<string | null>(null);
  const [theme, setTheme] = useState<"light" | "dark">("light");
  const mobile = openPath === path;
  useEffect(() => {
    const saved = localStorage.getItem("ticketsense-theme");
    if (saved === "dark") {
      document.documentElement.dataset.theme = saved;
      // The persisted preference is an external browser value.
      const frame = requestAnimationFrame(() => setTheme(saved));
      return () => cancelAnimationFrame(frame);
    }
  }, []);
  useEffect(() => {
    if (!mobile) return;
    const close = (event: KeyboardEvent) => { if (event.key === "Escape") setOpenPath(null); };
    window.addEventListener("keydown", close);
    return () => window.removeEventListener("keydown", close);
  }, [mobile]);
  function toggleTheme() {
    const next = theme === "dark" ? "light" : "dark";
    document.documentElement.dataset.theme = next;
    localStorage.setItem("ticketsense-theme", next);
    setTheme(next);
  }
  const current = sections.flatMap(group => group.items).find(item => item.href === path)?.label ?? "Workspace";
  return <div className={"shell" + (collapsed ? " shell-compact" : "") + (mobile ? " shell-open" : "")}>
    <a className="skip-link" href="#main">Skip to content</a>
    {mobile && <button className="mobile-overlay" type="button" onClick={() => setOpenPath(null)} aria-label="Close navigation" />}
    <aside className="sidebar" id="app-sidebar">
      <Link href="/" className="brand" onClick={() => setOpenPath(null)} aria-label="TicketSense overview">
        <span className="brand-icon"><TicketCheck size={21} /></span>
        <span className="brand-text"><strong>TicketSense</strong><small>Operations workspace</small></span>
      </Link>
      <button className="collapse" onClick={() => setCollapsed(!collapsed)} aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"} title={collapsed ? "Expand sidebar" : "Collapse sidebar"} aria-expanded={!collapsed}><ChevronsLeft size={17} /></button>
      <nav aria-label="Application">
        {sections.map(group => <div className="nav-group" key={group.title}>
          <div className="nav-label">{group.title}</div>
          {group.items.map(({label, href, icon: Icon}) => <Link key={href} href={href} title={label} onClick={() => setOpenPath(null)}
            className={"nav-item" + (path === href ? " nav-active" : "")} aria-current={path === href ? "page" : undefined} aria-label={label}>
            <Icon size={18} /><span>{label}</span>{path === href && <ChevronRight className="nav-arrow" size={14} />}
          </Link>)}
        </div>)}
      </nav>
      <div className="sidebar-bottom"><div className="workspace-icon"><BarChart3 size={17} /></div><div className="workspace-text"><strong>{product.workspace}</strong><small>Portfolio workspace</small></div><ChevronDown className="workspace-text" size={14} /></div>
    </aside>
    <div className="app-content">
      <header className="topbar">
        <div className="crumbs"><button className="mobile-menu icon-button" onClick={() => setOpenPath(mobile ? null : path)} aria-controls="app-sidebar" aria-expanded={mobile} aria-label={mobile ? "Close navigation" : "Open navigation"}>{mobile ? <X size={19} /> : <Menu size={19} />}</button>
          <span className="crumb-root">Workspace</span><ChevronRight size={14} className="crumb-root"/><strong>{current}</strong></div>
        <div className="top-actions"><span className="demo-badge"><span />Demo Mode</span>
          <button className="icon-button theme-toggle" title="Toggle color theme" aria-label={"Switch to " + (theme === "light" ? "dark" : "light") + " theme"} onClick={toggleTheme}>{theme === "light" ? <Moon size={18}/> : <Sun size={18}/>}</button>
        </div>
      </header>
      <main id="main" className="main-content">{children}</main>
    </div>
  </div>;
}
