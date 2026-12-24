import { GroupedBars } from "@/components/charts";
import { agentRuns } from "@/lib/evidence";
export function AgentChart() {
  return <GroupedBars data={agentRuns.map(({name, raw, final}) => ({name, raw, final}))} max={32} ticks={[0,8,16,24,32]} unit=" of 32"
    series={[{key: "raw", name: "Model's own action", color: "var(--chart)"}, {key: "final", name: "After the checker", color: "var(--chart-2)"}]}
    target={{value: 25.6, label: "80% target"}}
    label={"Correct actions of 32. " + agentRuns.map(r => `${r.name}: ${r.raw} raw, ${r.final} final`).join("; ")}/>;
}
