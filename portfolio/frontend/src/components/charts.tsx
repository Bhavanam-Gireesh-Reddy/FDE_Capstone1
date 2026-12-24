"use client";
import { Bar, BarChart, CartesianGrid, LabelList, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

type Series = { key: string; name: string; color: string };
export function GroupedBars({data, series, max, ticks, unit = "", target, label}: {
  data: readonly Record<string, string | number>[]; series: readonly Series[]; max: number; ticks: number[]; unit?: string;
  target?: { value: number; label: string }; label: string;
}) {
  return <><div className="chart" role="img" aria-label={label}>
    <ResponsiveContainer width="100%" height="100%" minWidth={220} minHeight={235}>
      <BarChart data={[...data]} margin={{left: -8, right: 6, top: 20, bottom: 1}} barGap={2} maxBarSize={44}>
        <CartesianGrid vertical={false} stroke="var(--line)"/>
        <XAxis dataKey="name" axisLine={false} tickLine={false} tickMargin={10} tick={{fill: "var(--muted)", fontSize: 12}} interval={0}/>
        <YAxis domain={[0,max]} ticks={ticks} axisLine={false} tickLine={false} tickFormatter={value => Number(value).toLocaleString("en-US")} tick={{fill: "var(--muted)", fontSize: 11}}/>
        <Tooltip cursor={{fill: "var(--surface-alt)"}} formatter={n => n + unit} contentStyle={{background: "var(--surface)", border: "1px solid var(--line)", borderRadius: 8, color: "var(--ink)"}} itemStyle={{color: "var(--ink)"}}/>
        {target && <ReferenceLine y={target.value} stroke="var(--muted)" strokeDasharray="5 4"/>}
        {series.map(s => <Bar key={s.key} dataKey={s.key} name={s.name} fill={s.color} radius={[4,4,0,0]} isAnimationActive={false}>
          <LabelList dataKey={s.key} position="top" fill="var(--ink)" fontSize={12} fontWeight={700} formatter={value => Number(value).toLocaleString("en-US")} style={{paintOrder: "stroke", stroke: "var(--surface)", strokeWidth: 5}}/></Bar>)}
      </BarChart>
    </ResponsiveContainer>
  </div>
  <div className="chart-legend">{series.map(s => <span key={s.key}><i style={{background: s.color}}/> {s.name}</span>)}{target && <span><span className="legend-dash legend-target"/> {target.label}</span>}</div></>;
}
