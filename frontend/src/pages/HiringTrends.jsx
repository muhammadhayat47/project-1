import { useEffect, useState } from "react";
import {
  ComposedChart, Area, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend,
} from "recharts";
import { Building2, TrendingUp, TrendingDown, Minus, Radio, ExternalLink } from "lucide-react";
import { api, apiErrorMessage } from "../api/client";
import { useToast } from "../context/ToastContext";
import Card from "../components/ui/Card";
import Badge from "../components/ui/Badge";
import Loader from "../components/ui/Loader";
import Button from "../components/ui/Button";
import LastUpdated from "../components/ui/LastUpdated";
import useDocumentTitle from "../hooks/useDocumentTitle";
import useInterval from "../hooks/useInterval";

const REFRESH_MS = 60000; // re-forecast on its own so the chart stays current

const MOMENTUM_META = {
  Accelerating: { tone: "forecast", icon: TrendingUp },
  Stable: { tone: "neutral", icon: Minus },
  Cooling: { tone: "high", icon: TrendingDown },
};

const SOURCE_META = {
  "recorded-postings": { label: "Real recorded job postings", tone: "forecast" },
  "live-jobs": { label: "Live job-board data", tone: "forecast" },
  "live-macro": { label: "Live market data", tone: "forecast" },
  model: { label: "Built-in market model", tone: "neutral" },
};

export default function HiringTrends() {
  useDocumentTitle("Hiring Trends");
  const toast = useToast();
  const [roles, setRoles] = useState([]);
  const [role, setRole] = useState("Software Engineer");
  const [location, setLocation] = useState("Global");
  const [horizon, setHorizon] = useState(6);
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState("");
  const [updatedAt, setUpdatedAt] = useState(null);

  useEffect(() => {
    api.get("/api/hiring/roles").then(({ data }) => setRoles(data.roles)).catch(() => {});
  }, []);

  async function fetchForecast({ background = false } = {}) {
    if (background) setRefreshing(true);
    else setLoading(true);
    if (!background) setError("");
    try {
      const { data } = await api.get("/api/hiring/forecast", { params: { role, location, horizon } });
      setData(data);
      setUpdatedAt(Date.now());
    } catch (err) {
      const msg = apiErrorMessage(err);
      if (!background) {
        setError(msg);
        toast.error(msg);
      }
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  }

  // Re-forecast right away when the role or horizon changes (location still
  // uses the button so typing doesn't fire a request per keystroke).
  useEffect(() => {
    fetchForecast();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [role, horizon]);

  // Keep the forecast current on its own for the same role/location/horizon.
  useInterval(() => fetchForecast({ background: true }), REFRESH_MS);

  const chartData = data
    ? [
        ...data.history.map((p) => ({ period: p.period, actual: p.value })),
        ...data.forecast.map((p) => ({ period: p.period, forecast: p.value, band: [p.lower, p.upper] })),
      ]
    : [];

  const Momentum = data ? MOMENTUM_META[data.hiring_momentum] : null;
  const weekly = data?.period_unit === "week";
  const hasChart = !!data && data.history.length > 0;

  return (
    <div className="space-y-6">
      <Card>
        <div className="flex flex-wrap items-end gap-4">
          <div>
            <label className="mb-1.5 block text-xs font-medium text-ink-300">Role</label>
            <select
              value={role}
              onChange={(e) => setRole(e.target.value)}
              className="w-56 rounded-lg border border-white/15 bg-white/5 px-3 py-2 text-sm text-white outline-none focus:border-glow-400"
            >
              {(roles.length ? roles : [role]).map((r) => (
                <option key={r} value={r} className="bg-ink-900 text-white">{r}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="mb-1.5 block text-xs font-medium text-ink-300">Location</label>
            <input
              value={location}
              onChange={(e) => setLocation(e.target.value)}
              className="w-40 rounded-lg border border-white/15 bg-white/5 px-3 py-2 text-sm text-white outline-none placeholder:text-ink-400 focus:border-glow-400"
              placeholder="Global"
            />
          </div>
          <div>
            <label className="mb-1.5 block text-xs font-medium text-ink-300">Forecast horizon: {horizon} months</label>
            <input
              type="range"
              min={1}
              max={12}
              value={horizon}
              onChange={(e) => setHorizon(Number(e.target.value))}
              className="w-40 accent-glow-500"
            />
          </div>
          <Button onClick={fetchForecast} loading={loading}>Update forecast</Button>
        </div>
      </Card>

      {loading && !data ? (
        <Loader label="Reading recorded job postings…" />
      ) : error && !data ? (
        <Card className="text-sm text-risk-high">{error}</Card>
      ) : data ? (
        <>
          {hasChart ? (
          <Card>
            <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
              <div>
                <p className="text-xs font-medium text-ink-400">{data.role} · {data.location}</p>
                <p className="font-display text-lg font-semibold text-white">
                  {weekly
                    ? `New job postings per week (real data), ${data.history.length}-week history${data.forecast.length ? ` + ${data.forecast.length}-week forecast` : " (no forecast yet)"}`
                    : `Hiring volume, 24-month history + ${horizon}-month forecast`}
                </p>
              </div>
              <div className="flex items-center gap-3">
                <LastUpdated timestamp={updatedAt} refreshing={refreshing} />
                {Momentum && (
                  <Badge tone={Momentum.tone} className="gap-1">
                    <Momentum.icon size={13} className="inline -mt-0.5" /> {data.hiring_momentum} · {data.monthly_growth_rate_pct}%/mo
                  </Badge>
                )}
              </div>
            </div>
            <ResponsiveContainer width="100%" height={340}>
              <ComposedChart data={chartData} margin={{ left: -10 }}>
                <defs>
                  <linearGradient id="bandFill" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#1FE39C" stopOpacity={0.35} />
                    <stop offset="100%" stopColor="#1FE39C" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.1)" vertical={false} />
                <XAxis dataKey="period" tick={{ fontSize: 11, fill: "#9AA1BC" }} tickLine={false} axisLine={{ stroke: "rgba(255,255,255,0.15)" }} />
                <YAxis tick={{ fontSize: 11, fill: "#9AA1BC" }} tickLine={false} axisLine={false} />
                <Tooltip contentStyle={{ borderRadius: 10, border: "1px solid rgba(255,255,255,0.15)", fontSize: 12, background: "#191C30", color: "#fff" }} labelStyle={{ color: "#fff" }} />
                <Legend wrapperStyle={{ fontSize: 12, color: "#C7CCDC" }} />
                <Area type="monotone" dataKey="band" stroke="none" fill="url(#bandFill)" name="Confidence band" legendType="none" />
                <Line type="monotone" dataKey="actual" stroke="#C7CCDC" strokeWidth={2} dot={false} name="Historical postings" />
                <Line type="monotone" dataKey="forecast" stroke="#1FE39C" strokeWidth={2.5} strokeDasharray="5 4" dot={{ r: 2, fill: "#1FE39C" }} name="Forecast" />
              </ComposedChart>
            </ResponsiveContainer>
          </Card>
          ) : (
            <Card>
              <p className="text-xs font-medium text-ink-400">{data.role} · {data.location}</p>
              <p className="font-display text-lg font-semibold text-white">Not enough real data yet</p>
              <p className="mt-2 text-sm text-ink-300">
                We only chart real job postings, never invented numbers. Postings seen on the live job boards are recorded
                in the database each time this page is used, so the chart fills in over the first few weeks.
              </p>
              {data.recording_since && (
                <p className="mt-2 text-xs text-ink-400">
                  Recording since {data.recording_since} · {data.records_stored ?? 0} real postings stored so far (all roles)
                </p>
              )}
            </Card>
          )}

          {!data.history_is_simulated && data.data_note && (
            <Card className="border-glow-400/20 bg-glow-500/5 text-sm text-ink-200">
              <strong className="text-white">About this data:</strong> {data.data_note}
              {data.has_real_data && data.recording_since && (
                <span className="mt-1 block text-xs text-ink-400">
                  Recording since {data.recording_since} · {data.records_stored ?? 0} real postings stored (all roles)
                </span>
              )}
            </Card>
          )}

          {data.suggested_roles?.length > 0 && (
            <Card>
              <p className="mb-1 text-sm font-medium text-white">Roles that already have real data</p>
              <p className="mb-3 text-xs text-ink-400">Click one to see its chart. Counts are real postings recorded from the job boards.</p>
              <div className="flex flex-wrap gap-2">
                {data.suggested_roles.map((s) => (
                  <button
                    key={s.role}
                    type="button"
                    onClick={() => setRole(s.role)}
                    className="rounded-full border border-glow-400/50 bg-glow-500/10 px-3 py-1 text-xs font-medium text-glow-200 transition-colors hover:bg-glow-500/20"
                  >
                    {s.role} <span className="text-ink-400">· {s.postings} postings</span>
                  </button>
                ))}
              </div>
            </Card>
          )}

          {data.history_is_simulated && (
            <Card className="border-amber-400/20 bg-amber-500/5 text-sm text-ink-200">
              <strong className="text-white">Note:</strong>{" "}
              {data.data_note ?? "The posting history is simulated, so treat it as an illustration of the forecast, not real hiring counts."}
            </Card>
          )}

          {data.month_to_date && (
            <Card className="flex flex-wrap items-center justify-between gap-4">
              <div className="flex items-center gap-3">
                <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-glow-500/15 text-glow-300">
                  <Radio size={18} />
                </span>
                <div>
                  <p className="text-xs text-ink-400">
                    This month so far ({data.month_to_date.period}) · {data.month_to_date.month_progress_pct}% of the month gone
                  </p>
                  <p className="font-display text-lg font-semibold text-white">
                    {data.month_to_date.posted_so_far} postings
                    <span className="ml-2 text-sm font-normal text-ink-300">
                      of ~{data.month_to_date.expected_full_month} expected
                    </span>
                  </p>
                </div>
              </div>
              <div className="flex flex-wrap items-center gap-2">
                <Badge tone={data.month_to_date.pace_vs_forecast_pct >= 0 ? "forecast" : "high"}>
                  {data.month_to_date.pace_vs_forecast_pct >= 0 ? "+" : ""}{data.month_to_date.pace_vs_forecast_pct}% vs pace
                </Badge>
                <Badge tone={(SOURCE_META[data.data_source] ?? SOURCE_META.model).tone}>
                  {(SOURCE_META[data.data_source] ?? SOURCE_META.model).label}
                  {data.data_source !== "model" && (Math.abs(data.market_signal_pct) < 0.05
                    ? " · neutral"
                    : ` · ${data.market_signal_pct >= 0 ? "+" : ""}${data.market_signal_pct}%`)}
                </Badge>
              </div>
              {data.market_signal_note && (
                <p className="w-full text-xs text-ink-400">{data.market_signal_note}</p>
              )}
            </Card>
          )}

          <Card>
            <p className="mb-1 flex items-center gap-2 font-display text-base font-semibold text-white">
              <Building2 size={17} className="text-glow-400" /> Top hiring companies for this role
            </p>
            <p className="mb-4 text-xs text-ink-400">
              {data.top_companies_source === "live"
                ? "Real companies with open vacancies right now. Click a company to open its newest posting."
                : data.top_companies_source === "sample"
                  ? "Sample names for illustration only. They are not real vacancies, so they are not clickable."
                  : "No open vacancies for this role were found on the live job boards right now, so there is no company list."}
            </p>
            <div className="divide-y divide-white/10">
              {data.top_hiring_companies.map((c) =>
                c.is_real && c.apply_url && c.apply_url !== "#" ? (
                  <a
                    key={c.company}
                    href={c.apply_url}
                    target="_blank"
                    rel="noreferrer"
                    title={`Open ${c.company}'s posting: ${c.newest_title}`}
                    className="group flex items-center justify-between gap-3 py-3 transition-colors hover:bg-white/5"
                  >
                    <span className="min-w-0">
                      <span className="flex items-center gap-1.5 text-sm font-medium text-white group-hover:text-glow-300">
                        {c.company} <ExternalLink size={12} className="shrink-0 opacity-60" />
                      </span>
                      <span className="block truncate text-xs text-ink-400">
                        {c.newest_title}
                        {c.location ? ` · ${c.location}` : ""}
                        {c.source_name ? ` · via ${c.source_name}` : ""}
                      </span>
                    </span>
                    <span className="flex shrink-0 items-center gap-3 text-sm text-ink-300">
                      <span>{c.open_roles} open {c.open_roles === 1 ? "role" : "roles"}</span>
                      <Badge tone="forecast">
                        {c.newest_posted_days_ago === 0 ? "posted today" : `${c.newest_posted_days_ago}d ago`}
                      </Badge>
                    </span>
                  </a>
                ) : (
                  <div key={c.company} className="flex items-center justify-between py-3 opacity-80">
                    <span className="text-sm font-medium text-white">{c.company}</span>
                    <div className="flex items-center gap-4 text-sm text-ink-300">
                      <span>{c.open_roles} open roles</span>
                      <Badge tone={c.hiring_trend_pct >= 0 ? "forecast" : "high"}>
                        {c.hiring_trend_pct >= 0 ? "+" : ""}{c.hiring_trend_pct}%
                      </Badge>
                      <Badge tone="neutral">sample</Badge>
                    </div>
                  </div>
                )
              )}
            </div>
          </Card>
        </>
      ) : null}
    </div>
  );
}
