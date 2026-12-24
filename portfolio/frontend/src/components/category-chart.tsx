"use client";
import { Bar, BarChart, CartesianGrid, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { categories } from "@/lib/evidence";

export function CategoryChart() {
  return <div className="chart" role="img" aria-label={categories.map(c => c.label + ": " + c.accuracy + "%").join(", ")}>
    <ResponsiveContainer width="100%" height="100%" minWidth={240} minHeight={235}>
      <BarChart data={categories} margin={{left: -14, right: 6, top: 14, bottom: 1}} barSize={38}>
        <CartesianGrid vertical={false} stroke="var(--line)" strokeDasharray="4 4" />
        <XAxis dataKey="label" axisLine={false} tickLine={false} tickMargin={12} tick={{fill: "var(--muted)", fontSize: 11}} interval={0} />
        <YAxis domain={[0,100]} ticks={[0,25,50,75,100]} tickFormatter={n => n + "%"} axisLine={false} tickLine={false} tick={{fill: "var(--muted)", fontSize: 11}} />
        <Tooltip cursor={{fill: "var(--surface-alt)"}} formatter={(n) => n + "%"} contentStyle={{background: "var(--surface)", border: "1px solid var(--line)", borderRadius: 8, color:"var(--ink)"}} />
        <Bar dataKey="accuracy" name="Accuracy" fill="var(--chart)" radius={[5,5,0,0]} isAnimationActive={false} />
        <ReferenceLine y={85} stroke="var(--chart-target)" strokeDasharray="5 4" />
      </BarChart>
    </ResponsiveContainer>
  </div>;
}
