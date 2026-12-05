import { TrendingUp, TrendingDown, GraduationCap, Users } from "lucide-react";
import Card from "./ui/Card";

/**
 * Real, official job outlook for a job title: the US Bureau of Labor Statistics' 10-year employment
 * projection (growth, yearly openings, what an entrant typically needs). Shown wherever the app
 * talks about a job's future. Renders nothing when no official occupation fits the title.
 */
export default function OfficialOutlook({ outlook, className = "" }) {
  if (!outlook) return null;
  const up = outlook.growth_pct >= 0;
  const Arrow = up ? TrendingUp : TrendingDown;
  return (
    <Card className={className}>
      <p className="mb-1 text-xs font-medium text-glow-300">
        Real data · official US job outlook {outlook.period}
      </p>
      <p className="mb-3 text-xs text-ink-400">
        U.S. Bureau of Labor Statistics projection for <em>{outlook.occupation}</em>
        {outlook.match === "closest" ? " (the closest official job category to this title)" : ""}.
      </p>
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
        <div className="rounded-lg bg-white/5 p-3">
          <p className="flex items-center gap-1.5 text-xs text-ink-400">
            <Arrow size={13} className={up ? "text-glow-300" : "text-amber-300"} /> Projected growth
          </p>
          <p className={`font-display text-lg font-semibold ${up ? "text-glow-300" : "text-amber-300"}`}>
            {up ? "+" : ""}
            {outlook.growth_pct}%
          </p>
          <p className="text-xs text-ink-300">
            {outlook.label} (all jobs: +{outlook.all_occupations_growth_pct}%)
          </p>
        </div>
        <div className="rounded-lg bg-white/5 p-3">
          <p className="flex items-center gap-1.5 text-xs text-ink-400">
            <Users size={13} /> Openings per year
          </p>
          <p className="font-display text-lg font-semibold text-white">{outlook.openings_per_year.toLocaleString()}</p>
          <p className="text-xs text-ink-300">new jobs plus people who retire or switch</p>
        </div>
        <div className="rounded-lg bg-white/5 p-3">
          <p className="flex items-center gap-1.5 text-xs text-ink-400">
            <GraduationCap size={13} /> Typical entry requirement
          </p>
          <p className="text-sm font-semibold text-white">{outlook.education}</p>
          <p className="text-xs text-ink-300">Related experience: {outlook.experience}</p>
        </div>
      </div>
      <p className="mt-3 text-[11px] text-ink-400">
        These are projections for the United States, not guarantees. Source: {outlook.source}.
      </p>
    </Card>
  );
}
