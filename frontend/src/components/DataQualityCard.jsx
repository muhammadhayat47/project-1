import { useEffect, useState } from "react";
import { ShieldCheck, ChevronDown } from "lucide-react";
import { api } from "../api/client";
import Card from "./ui/Card";

const STATUS_STYLE = {
  real: { label: "Real", bar: "bg-glow-400", chip: "bg-glow-500/15 text-glow-300" },
  derived: { label: "Calculated from real data", bar: "bg-signal-400", chip: "bg-signal-500/15 text-signal-300" },
  estimate: { label: "Estimate", bar: "bg-amber-400", chip: "bg-amber-500/15 text-amber-300" },
};

/**
 * "How real is the data in this app?" The figures come from the backend's provenance register
 * (GET /api/dashboard/data-quality), so they always match what the code really does.
 */
export default function DataQualityCard({ className = "" }) {
  const [info, setInfo] = useState(null);
  const [open, setOpen] = useState(false);

  useEffect(() => {
    api
      .get("/api/dashboard/data-quality")
      .then(({ data }) => setInfo(data))
      .catch(() => {}); // a bonus card: never break the dashboard if it fails
  }, []);

  if (!info) return null;
  const parts = [
    ["real", info.real_pct],
    ["derived", info.real_or_derived_pct - info.real_pct],
    ["estimate", info.estimate_pct],
  ];

  return (
    <Card className={className}>
      <div className="flex flex-wrap items-center justify-between gap-2">
        <p className="flex items-center gap-2 font-display text-base font-semibold text-white">
          <ShieldCheck size={17} className="text-glow-400" /> How real is the data in this app?
        </p>
        <button
          type="button"
          onClick={() => setOpen((v) => !v)}
          className="flex items-center gap-1 text-xs text-ink-300 hover:text-white"
        >
          {open ? "Hide details" : "See every item"} <ChevronDown size={13} className={open ? "rotate-180" : ""} />
        </button>
      </div>

      <div className="mt-3 flex h-3 overflow-hidden rounded-full bg-white/10">
        {parts.map(([key, pct]) => (
          <div key={key} className={STATUS_STYLE[key].bar} style={{ width: `${pct}%` }} title={`${STATUS_STYLE[key].label}: ${pct}%`} />
        ))}
      </div>
      <div className="mt-2 flex flex-wrap gap-x-5 gap-y-1 text-xs text-ink-300">
        <span>
          <strong className="text-glow-300">{info.real_pct}%</strong> real (from a named source)
        </span>
        <span>
          <strong className="text-signal-300">{(info.real_or_derived_pct - info.real_pct).toFixed(1)}%</strong> calculated from real data
        </span>
        <span>
          <strong className="text-amber-300">{info.estimate_pct}%</strong> estimates
        </span>
        <span className="text-ink-400">
          Real + calculated: <strong className="text-white">{info.real_or_derived_pct}%</strong>
        </span>
      </div>
      <p className="mt-2 text-[11px] text-ink-400">{info.note}</p>

      {open && (
        <div className="mt-4 space-y-4">
          {info.features.map((f) => (
            <div key={f.feature}>
              <p className="mb-1 text-sm font-medium text-white">{f.feature}</p>
              <ul className="space-y-1">
                {f.items.map((it) => (
                  <li key={it.item} className="flex flex-wrap items-center gap-2 text-xs text-ink-300">
                    <span className={`rounded-full px-2 py-0.5 ${STATUS_STYLE[it.status].chip}`}>{STATUS_STYLE[it.status].label}</span>
                    <span className="text-white">{it.item}</span>
                    <span className="text-ink-400">
                      · {it.source}
                      {it.hidden_by_default ? " · hidden unless you ask" : ""}
                    </span>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>
      )}
    </Card>
  );
}
