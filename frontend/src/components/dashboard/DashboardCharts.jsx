import { useEffect, useState } from "react";
import { ResponsiveContainer, LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid } from "recharts";
import { api } from "../../api/client";
import Card from "../ui/Card";
import Loader from "../ui/Loader";

const AXIS = { fill: "#9AA1BC", fontSize: 11 };
const GRID = "rgba(255,255,255,0.08)";
const TOOLTIP = {
  background: "#0F1428",
  border: "1px solid rgba(255,255,255,0.12)",
  borderRadius: 10,
  fontSize: 12,
  color: "#fff",
};
const usd = (v) => `$${Math.round(v).toLocaleString()}`;
const usdShort = (v) => `$${Math.round(v / 1000)}k`;

// Loads one endpoint and reloads when the role changes or the dashboard refreshes. The previous
// data stays on screen while it reloads, so the chart never flickers or blanks out.
function useApiData(path, params, refreshKey) {
  const [state, setState] = useState({ data: null, loading: true, error: false });
  const paramsKey = JSON.stringify(params);

  useEffect(() => {
    let cancelled = false;
    api
      .get(path, { params })
      .then(({ data }) => {
        if (!cancelled) setState({ data, loading: false, error: false });
      })
      .catch(() => {
        if (!cancelled) setState((s) => ({ ...s, loading: false, error: s.data === null }));
      });
    return () => {
      cancelled = true;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [path, paramsKey, refreshKey]);

  return state;
}

function Legend({ items }) {
  return (
    <div className="mt-3 flex flex-wrap items-center gap-x-5 gap-y-1 text-xs text-ink-300">
      {items.map((i) => (
        <span key={i.label} className="flex items-center gap-1.5">
          <span
            className="inline-block w-5 border-t-2"
            style={{ borderColor: i.color, borderStyle: i.dashed ? "dashed" : "solid" }}
          />
          {i.label}
        </span>
      ))}
    </div>
  );
}

function ChartShell({ title, subtitle, children }) {
  return (
    <Card>
      <p className="font-display text-base font-semibold text-white">{title}</p>
      <p className="mb-4 mt-0.5 text-xs text-ink-400">{subtitle}</p>
      {children}
    </Card>
  );
}

function SalaryTrendChart({ role, refreshKey }) {
  const { data, loading, error } = useApiData("/api/salary/trend", { role }, refreshKey);

  // "Today" belongs to both lines so the solid and dotted parts join without a gap.
  const rows = (data?.series || []).map((p) => ({
    label: p.label,
    actual: p.kind !== "projected" ? p.salary_usd : null,
    projected: p.kind !== "past" ? p.salary_usd : null,
  }));

  return (
    <ChartShell
      title={`Salary trend · ${role}`}
      subtitle="Global median, USD per year. Last 12 months, then a 10-year projection (model estimate: assumes today's growth continues)."
    >
      {loading && !data ? (
        <Loader label="Loading chart…" />
      ) : error ? (
        <p className="text-sm text-ink-300">Couldn't load this chart right now.</p>
      ) : (
        <>
          <div className="h-60 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={rows} margin={{ top: 8, right: 12, bottom: 0, left: 0 }}>
                <CartesianGrid stroke={GRID} vertical={false} />
                <XAxis dataKey="label" tick={AXIS} tickLine={false} axisLine={false} interval="preserveStartEnd" minTickGap={24} />
                <YAxis
                  tick={AXIS}
                  tickLine={false}
                  axisLine={false}
                  width={48}
                  tickFormatter={usdShort}
                  domain={[(min) => Math.floor(min * 0.97), (max) => Math.ceil(max * 1.03)]}
                />
                <Tooltip contentStyle={TOOLTIP} formatter={(v, name) => [usd(v), name === "projected" ? "Projected" : "Past & today"]} />
                <Line type="monotone" dataKey="actual" stroke="#9AA0FB" strokeWidth={2.5} dot={false} connectNulls={false} name="actual" />
                <Line
                  type="monotone"
                  dataKey="projected"
                  stroke="#4DF5B8"
                  strokeWidth={2.5}
                  strokeDasharray="6 5"
                  dot={false}
                  connectNulls={false}
                  name="projected"
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
          <Legend
            items={[
              { label: "Past & today", color: "#9AA0FB" },
              { label: "Projected", color: "#4DF5B8", dashed: true },
            ]}
          />
        </>
      )}
    </ChartShell>
  );
}

function HiringTrendChart({ role, refreshKey }) {
  const { data, loading, error } = useApiData("/api/hiring/forecast", { role, location: "Global", horizon: 3 }, refreshKey);

  const history = data?.history || [];
  const forecast = data?.forecast || [];
  const hasChart = history.length > 0;
  const weekly = data?.period_unit === "week";

  // The forecast line starts from the last real point so the two parts join up.
  const rows = [
    ...history.map((p, i) => ({
      period: p.period,
      actual: p.value,
      forecast: i === history.length - 1 ? p.value : null,
    })),
    ...forecast.map((p) => ({ period: p.period, actual: null, forecast: p.value })),
  ];

  return (
    <ChartShell
      title={`Hiring trend · ${role}`}
      subtitle={
        data?.history_is_simulated
          ? "Demo data (simulated): new job postings per month."
          : "New job postings per week, counted from real postings recorded from live job boards. Dotted = short forecast."
      }
    >
      {loading && !data ? (
        <Loader label="Loading chart…" />
      ) : error ? (
        <p className="text-sm text-ink-300">Couldn't load this chart right now.</p>
      ) : hasChart ? (
        <>
          <div className="h-60 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={rows} margin={{ top: 8, right: 12, bottom: 0, left: 0 }}>
                <CartesianGrid stroke={GRID} vertical={false} />
                <XAxis
                  dataKey="period"
                  tick={AXIS}
                  tickLine={false}
                  axisLine={false}
                  interval="preserveStartEnd"
                  minTickGap={20}
                  tickFormatter={(p) => (weekly ? p.slice(5) : p)}
                />
                <YAxis tick={AXIS} tickLine={false} axisLine={false} width={36} allowDecimals={false} />
                <Tooltip
                  contentStyle={TOOLTIP}
                  labelFormatter={(p) => (weekly ? `Week ${p.slice(5)} (${p.slice(0, 4)})` : p)}
                  formatter={(v, name) => [Math.round(v), name === "forecast" ? "Forecast" : "Postings"]}
                />
                <Line type="monotone" dataKey="actual" stroke="#1FE39C" strokeWidth={2.5} dot={{ r: 2.5 }} connectNulls={false} name="actual" />
                <Line
                  type="monotone"
                  dataKey="forecast"
                  stroke="#9AA0FB"
                  strokeWidth={2.5}
                  strokeDasharray="6 5"
                  dot={false}
                  connectNulls={false}
                  name="forecast"
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
          <Legend
            items={[
              { label: "Postings", color: "#1FE39C" },
              { label: "Forecast", color: "#9AA0FB", dashed: true },
            ]}
          />
        </>
      ) : (
        <div className="flex h-60 flex-col items-center justify-center rounded-lg border border-dashed border-white/15 px-6 text-center">
          <p className="font-medium text-white">Not enough real data yet</p>
          <p className="mt-1 max-w-sm text-xs text-ink-300">
            We only chart real job postings, never invented numbers. The chart appears once enough postings for this role
            have been recorded from the live job boards.
          </p>
        </div>
      )}
    </ChartShell>
  );
}

export default function DashboardCharts({ role, refreshKey }) {
  if (!role) return null;
  return (
    <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
      <SalaryTrendChart role={role} refreshKey={refreshKey} />
      <HiringTrendChart role={role} refreshKey={refreshKey} />
    </div>
  );
}
