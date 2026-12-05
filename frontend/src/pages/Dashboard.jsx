import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  FileText, Compass, SendHorizonal, CheckCircle2, ArrowRight, TrendingUp, Globe2, ShieldAlert, DollarSign, Activity,
} from "lucide-react";
import { api } from "../api/client";
import { useAuth } from "../context/AuthContext";
import StatCard from "../components/ui/StatCard";
import Card from "../components/ui/Card";
import Loader from "../components/ui/Loader";
import LastUpdated from "../components/ui/LastUpdated";
import DashboardCharts from "../components/dashboard/DashboardCharts";
import useDocumentTitle from "../hooks/useDocumentTitle";
import useInterval from "../hooks/useInterval";
import DataQualityCard from "../components/DataQualityCard";

const REFRESH_MS = 30000; // keep the dashboard numbers live without a manual reload

const QUICK_LINKS = [
  { to: "/app/hiring-trends", icon: TrendingUp, label: "Hiring Trends", desc: "See where demand is heading" },
  { to: "/app/salary-map", icon: Globe2, label: "Salary Map", desc: "Compare pay across countries" },
  { to: "/app/copilot", icon: Compass, label: "Career Copilot", desc: "Get your 90-day roadmap" },
  { to: "/app/risk", icon: ShieldAlert, label: "Risk Assessment", desc: "Check a role's automation risk" },
];

export default function Dashboard() {
  useDocumentTitle("Dashboard");
  const { user, isAuthenticated } = useAuth();
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [loadError, setLoadError] = useState(false);
  const [updatedAt, setUpdatedAt] = useState(null);
  const [pulse, setPulse] = useState(null); // live market snapshot
  const [pulseUpdatedAt, setPulseUpdatedAt] = useState(null);
  const [pulseRefreshing, setPulseRefreshing] = useState(false);

  function fetchSummary({ background = false } = {}) {
    if (background) setRefreshing(true);
    api
      .get("/api/dashboard/summary")
      .then(({ data }) => {
        setSummary(data);
        setLoadError(false);
        setUpdatedAt(Date.now());
      })
      .catch(() => setLoadError(true))
      .finally(() => {
        setLoading(false);
        setRefreshing(false);
      });
  }

  useEffect(() => {
    fetchSummary();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // Keep the dashboard current on its own — no button press needed.
  function fetchPulse({ background = false } = {}) {
    if (background) setPulseRefreshing(true);
    api
      .get("/api/dashboard/market-pulse")
      .then(({ data }) => {
        setPulse(data);
        setPulseUpdatedAt(Date.now());
      })
      .catch(() => {}) // the pulse is a bonus view: never break the dashboard if it fails
      .finally(() => setPulseRefreshing(false));
  }

  useEffect(() => {
    fetchPulse();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [isAuthenticated]);

  useInterval(() => {
    fetchSummary({ background: true });
    fetchPulse({ background: true });
  }, REFRESH_MS);

  return (
    <div className="space-y-8">
      <div className="flex flex-wrap items-start justify-between gap-2">
        <div>
          <h2 className="font-display text-2xl font-semibold text-white">
            {isAuthenticated ? `Welcome back, ${user.full_name.split(" ")[0]}` : "Welcome to CareerNova AI"}
          </h2>
          <p className="mt-1 text-ink-300">
            {isAuthenticated
              ? "Here's where your career plan stands today."
              : "Explore every module free — log in to save your progress across sessions."}
          </p>
        </div>
        <LastUpdated timestamp={updatedAt} refreshing={refreshing} className="mt-1.5" />
      </div>

      {!isAuthenticated && (
        <Card className="flex flex-col items-start justify-between gap-4 border-glow-400/20 bg-glow-500/5 sm:flex-row sm:items-center">
          <div>
            <p className="font-medium text-white">You're browsing in demo mode</p>
            <p className="text-sm text-ink-300">Create a free account to save your resume, roadmap, and application queue.</p>
          </div>
          <Link to="/register" className="inline-flex shrink-0 items-center gap-1.5 rounded-lg bg-gradient-to-r from-glow-500 to-glow-600 px-4 py-2 text-sm font-semibold text-ink-950 shadow-glow hover:brightness-110">
            Create account <ArrowRight size={15} />
          </Link>
        </Card>
      )}

      {loading ? (
        <Loader label="Loading your summary…" />
      ) : loadError ? (
        <Card className="text-sm text-ink-300">Couldn't load your summary right now — the numbers below will catch up once the backend is reachable.</Card>
      ) : (
        <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
          <StatCard icon={FileText} label="Resumes uploaded" value={summary?.resumes_uploaded ?? 0} tone="signal" />
          <StatCard icon={Compass} label="Roadmaps generated" value={summary?.roadmaps_generated ?? 0} tone="forecast" />
          <StatCard icon={SendHorizonal} label="Applications queued" value={summary?.applications_in_queue ?? 0} tone="signal" />
          <StatCard icon={CheckCircle2} label="Applications sent" value={summary?.applications_applied ?? 0} tone="forecast" />
        </div>
      )}

      {pulse && (
        <div className="space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h3 className="font-display text-base font-semibold text-white">
              Live market pulse <span className="font-normal text-ink-400">· {pulse.focus_role}</span>
            </h3>
            <LastUpdated timestamp={pulseUpdatedAt} refreshing={pulseRefreshing} />
          </div>

          <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
            <Card className="flex items-center gap-3">
              <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-glow-500/15 text-glow-300">
                <DollarSign size={18} />
              </span>
              <div>
                <p className="text-xs text-ink-400">Global median salary</p>
                <p className="font-display text-lg font-semibold text-white">
                  ${Math.round(pulse.salary.global_median_usd).toLocaleString()}
                </p>
                <p className="text-xs text-ink-300">
                  {pulse.salary.trend} · {pulse.salary.growth_pct_yearly}% / year
                  {pulse.salary.data_source !== "model" && <span className="ml-1.5 text-glow-300">· live</span>}
                </p>
              </div>
            </Card>

            <Card className="flex items-center gap-3">
              <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-signal-500/15 text-signal-300">
                <Activity size={18} />
              </span>
              <div>
                <p className="text-xs text-ink-400">Hiring momentum</p>
                <p className="font-display text-lg font-semibold text-white">{pulse.hiring.momentum}</p>
                <p className="text-xs text-ink-300">
                  {pulse.hiring.has_real_data || pulse.hiring.month_to_date
                    ? `${pulse.hiring.monthly_growth_rate_pct}% / month`
                    : "Real data is still being recorded"}
                  {pulse.hiring.data_source !== "model" && <span className="ml-1.5 text-glow-300">· live</span>}
                </p>
              </div>
            </Card>

            {pulse.hiring.month_to_date ? (
              <Card className="flex items-center gap-3">
                <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-glow-500/15 text-glow-300">
                  <TrendingUp size={18} />
                </span>
                <div>
                  <p className="text-xs text-ink-400">This month so far ({pulse.hiring.month_to_date.period})</p>
                  <p className="font-display text-lg font-semibold text-white">
                    {pulse.hiring.month_to_date.posted_so_far} postings
                  </p>
                  <p className={`text-xs ${pulse.hiring.month_to_date.pace_vs_forecast_pct >= 0 ? "text-glow-300" : "text-amber-300"}`}>
                    {pulse.hiring.month_to_date.pace_vs_forecast_pct >= 0 ? "+" : ""}{pulse.hiring.month_to_date.pace_vs_forecast_pct}% vs pace
                  </p>
                </div>
              </Card>
            ) : (
              <Card className="flex items-center gap-3">
                <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-glow-500/15 text-glow-300">
                  <TrendingUp size={18} />
                </span>
                <div>
                  <p className="text-xs text-ink-400">Hiring data</p>
                  <p className="font-display text-lg font-semibold text-white">
                    {pulse.hiring.has_real_data ? "Real postings" : "Not enough yet"}
                  </p>
                  <p className="text-xs text-ink-300">
                    {pulse.hiring.has_real_data
                      ? "Counted weekly from live job boards"
                      : "Grows each time the job boards are checked"}
                  </p>
                </div>
              </Card>
            )}
          </div>

          {/* The line charts change slowly, so they reload at most every 5 minutes (not on every 30 s tick). */}
          <DashboardCharts role={pulse.focus_role} refreshKey={Math.floor((pulseUpdatedAt || 0) / (5 * 60 * 1000))} />

          <Card>
            <p className="mb-1 font-display text-base font-semibold text-white">Market movers</p>
            <p className="mb-4 text-xs text-ink-400">How fast pay is growing per year for each role (built-in market model)</p>
            <div className="space-y-3">
              {pulse.movers.map((m) => {
                const top = Math.max(...pulse.movers.map((x) => x.growth_pct_yearly), 1);
                return (
                  <div key={m.role}>
                    <div className="mb-1 flex items-center justify-between text-sm">
                      <span className="text-white">{m.role}</span>
                      <span className={m.trend === "Cooling" ? "text-amber-300" : m.trend === "Rising" ? "text-glow-300" : "text-ink-300"}>
                        {m.growth_pct_yearly}% / yr · {m.trend}
                      </span>
                    </div>
                    <div className="h-1.5 overflow-hidden rounded-full bg-white/10">
                      <div
                        className={`h-full rounded-full transition-all duration-700 ${m.trend === "Cooling" ? "bg-amber-400" : "bg-glow-400"}`}
                        style={{ width: `${Math.max(4, (m.growth_pct_yearly / top) * 100)}%` }}
                      />
                    </div>
                  </div>
                );
              })}
            </div>
          </Card>
        </div>
      )}

      <div>
        <DataQualityCard className="mb-6" />
        <h3 className="mb-3 font-display text-base font-semibold text-white">Jump back in</h3>
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {QUICK_LINKS.map(({ to, icon: Icon, label, desc }) => (
            <Link
              key={to}
              to={to}
              className="group rounded-xl2 border border-white/10 bg-ink-900/60 p-5 shadow-glow backdrop-blur-xl transition-all hover:-translate-y-0.5 hover:border-glow-400/40"
            >
              <span className="flex h-9 w-9 items-center justify-center rounded-lg bg-white/10 text-glow-300 transition-colors group-hover:bg-glow-500 group-hover:text-ink-950">
                <Icon size={17} />
              </span>
              <p className="mt-3 font-medium text-white">{label}</p>
              <p className="mt-1 text-xs text-ink-400">{desc}</p>
            </Link>
          ))}
        </div>
      </div>
    </div>
  );
}
