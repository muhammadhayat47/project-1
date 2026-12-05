import { useEffect, useRef, useState } from "react";
import { ComposableMap, Geographies, Geography, Marker } from "react-simple-maps";
import {
  LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend,
} from "recharts";
import OfficialOutlook from "../components/OfficialOutlook";
import { Globe2, ArrowUpDown, Info, TrendingUp, Wifi, DollarSign, X, MousePointerClick, RefreshCw } from "lucide-react";
import { api, apiErrorMessage } from "../api/client";
import { useToast } from "../context/ToastContext";
import Card from "../components/ui/Card";
import Loader from "../components/ui/Loader";
import Button from "../components/ui/Button";
import useDocumentTitle from "../hooks/useDocumentTitle";
import useInterval from "../hooks/useInterval";
import LastUpdated from "../components/ui/LastUpdated";

const REFRESH_MS = 60000; // default auto-update interval
// Choices for the "Auto-update every ..." dropdown.
const UPDATE_INTERVALS = [
  [30000, "30 sec"],
  [60000, "1 min"],
  [300000, "5 min"],
  [900000, "15 min"],
];

// Remember the person's auto-update choice between visits (storage can be blocked, so guard it).
function readPref(key, fallback) {
  try {
    return window.localStorage.getItem(key) ?? fallback;
  } catch {
    return fallback;
  }
}
function writePref(key, value) {
  try {
    window.localStorage.setItem(key, String(value));
  } catch {
    /* ignore */
  }
}
const GEO_URL = "https://cdn.jsdelivr.net/npm/world-atlas@2/countries-110m.json";
// The map is drawn on an 800x450 canvas with an equirectangular projection
// centred on [0, 0]. 126 = 800 / (2*pi), so the whole world fits the width
// exactly (a larger scale pushes far-east countries like New Zealand off the map).
const MAP_SCALE = 126;
// The same equirectangular maths, used to place the HTML popup exactly over the
// clicked dot. It only matches the SVG because <ComposableMap> below is given
// the same width/height/projection (its defaults are 800x600 + geoEqualEarth).
function project(lon, lat, width, height) {
  const λ = (lon * Math.PI) / 180;
  const φ = (lat * Math.PI) / 180;
  // Equirectangular approximation (good enough for label placement at this scale)
  const x = width / 2 + (λ * MAP_SCALE * width) / 800;
  const y = height / 2 - (φ * MAP_SCALE * width) / 800;
  return [x, y];
}

function formatUsd(n) {
  return `$${Math.round(n).toLocaleString()}`;
}

// How far ahead to project salaries (years). 0 = today's market.
const OUTLOOKS = [
  [0, "Today"],
  [1, "+1 year"],
  [3, "+3 years"],
  [5, "+5 years"],
  [10, "+10 years"],
];

const TREND_STYLE = {
  Rising: "text-glow-300",
  Stable: "text-ink-300",
  Cooling: "text-amber-300",
};

function formatAsOf(iso) {
  if (!iso) return "";
  return new Date(`${iso}T00:00:00`).toLocaleDateString(undefined, { month: "long", year: "numeric" });
}

// Columns whose changes we track between updates, so every column can show ▲/▼ when it moves.
const TRACKED = ["median_salary_usd", "growth_pct_yearly", "remote_share_pct", "demand_index", "salary_low_usd", "salary_high_usd", "trend"];

// Small "▲ / ▼ amount" tag shown next to a value that changed at the latest update.
function Delta({ value, unit = "", digits = 0, money = false }) {
  if (!value || Math.abs(value) < 0.5 * 10 ** -digits) return null;
  const up = value > 0;
  return (
    <span className={`ml-1.5 text-xs font-medium ${up ? "text-glow-300" : "text-amber-300"}`}>
      {up ? "▲" : "▼"} {money ? formatUsd(Math.abs(value)) : `${Math.abs(value).toFixed(digits)}${unit}`}
    </span>
  );
}

// A "LIVE" switch with a pulsing dot. When on, the page re-checks the market on a timer by itself.
function LiveToggle({ on, onToggle, refreshing, updatedAt, intervalMs }) {
  const every = (UPDATE_INTERVALS.find(([ms]) => ms === intervalMs) ?? [0, "1 min"])[1];
  return (
    <div className="flex flex-wrap items-center gap-2">
      <button
        type="button"
        role="switch"
        aria-checked={on}
        onClick={onToggle}
        title={on ? "Click to stop automatic updates" : "Click to update automatically"}
        className={`flex items-center gap-2 rounded-full border px-3 py-1 text-xs font-semibold tracking-wide transition-colors ${
          on
            ? "border-glow-400 bg-glow-500/20 text-glow-200"
            : "border-white/15 text-ink-300 hover:bg-white/10 hover:text-white"
        }`}
      >
        <span className="relative flex h-2.5 w-2.5">
          {on && <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-glow-400 opacity-75" />}
          <span className={`relative inline-flex h-2.5 w-2.5 rounded-full ${on ? "bg-glow-400" : "bg-white/30"}`} />
        </span>
        {on ? "LIVE" : "Live off"}
      </button>
      <span className="text-[11px] text-ink-400">
        {on ? `checks the market every ${every}` : "turn on to update automatically"}
      </span>
      <LastUpdated timestamp={updatedAt} refreshing={refreshing} />
    </div>
  );
}

export default function SalaryMap() {
  useDocumentTitle("Salary Map");
  const toast = useToast();
  const [role, setRole] = useState("Data Scientist");
  const [inputRole, setInputRole] = useState("Data Scientist");
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [sortKey, setSortKey] = useState("median_salary_usd");
  // Remote share and Demand index are rough estimates (no free real source), so they stay hidden unless asked for.
  const [showEstimates, setShowEstimates] = useState(false);
  const [selected, setSelected] = useState(null); // clicked country — stays open until closed
  const [mapSize, setMapSize] = useState({ width: 800, height: 450 });
  const mapContainerElRef = useRef(null);
  const [roleOptions, setRoleOptions] = useState([]);
  const [refreshing, setRefreshing] = useState(false);
  const [updatedAt, setUpdatedAt] = useState(null);
  const [yearsAhead, setYearsAhead] = useState(0);
  const [trend, setTrend] = useState(null); // salary-over-time series for the line graph
  const [changes, setChanges] = useState({}); // country_code -> salary change at the latest refresh
  const prevPointsRef = useRef(null);
  const [autoUpdate, setAutoUpdate] = useState(() => readPref("salaryMap.auto", "on") === "on");
  const [intervalMs, setIntervalMs] = useState(() => {
    const saved = Number(readPref("salaryMap.interval", String(REFRESH_MS)));
    return UPDATE_INTERVALS.some(([ms]) => ms === saved) ? saved : REFRESH_MS;
  });

  // Role suggestions (65+ fields) for the search box's dropdown list.
  useEffect(() => {
    api
      .get("/api/hiring/roles")
      .then(({ data }) => setRoleOptions(data.roles))
      .catch(() => {});
  }, []);

  // Returns how many countries' salary changed since the previous update (null on failure).
  async function fetchMap(r, years, { background = false, notify = false } = {}) {
    // A background refresh must not blank the map, clear the open popup, or
    // pop an error toast — it just quietly swaps in fresh numbers.
    if (background) {
      setRefreshing(true);
    } else {
      setLoading(true);
      setError("");
      setSelected(null);
    }
    try {
      const { data } = await api.get("/api/salary/map", { params: { role: r, years_ahead: years } });
      // Work out what moved since the previous update, for EVERY column, so the table can
      // show a live up/down change instead of silently swapping numbers.
      const key = `${r}|${years}`;
      const prev = prevPointsRef.current;
      const sameView = background && prev && prev.key === key;
      const diffs = {};
      if (sameView) {
        data.points.forEach((p) => {
          const before = prev.values[p.country_code];
          if (!before) return;
          const d = {};
          TRACKED.forEach((f) => {
            if (before[f] !== p[f]) d[f] = f === "trend" ? before[f] : p[f] - before[f];
          });
          if (Object.keys(d).length) diffs[p.country_code] = d;
        });
      }
      setChanges((old) => {
        if (!sameView) return {};
        const merged = { ...old };
        Object.entries(diffs).forEach(([code, d]) => {
          merged[code] = { ...(old[code] || {}), ...d };
        });
        return merged;
      });
      prevPointsRef.current = {
        key,
        values: Object.fromEntries(
          data.points.map((p) => [p.country_code, Object.fromEntries(TRACKED.map((f) => [f, p[f]]))])
        ),
      };
      setData(data);
      setUpdatedAt(Date.now());
      return Object.keys(diffs).length;
    } catch (err) {
      if (!background || notify) {
        const msg = apiErrorMessage(err);
        if (!background) setError(msg);
        toast.error(msg);
      }
      return null;
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  }

  useEffect(() => {
    fetchMap(role, yearsAhead);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [role, yearsAhead]);

  async function fetchTrend(r, code) {
    try {
      const { data } = await api.get("/api/salary/trend", { params: { role: r, country_code: code || undefined } });
      setTrend(data);
    } catch {
      // The graph is a bonus view: never block the page if it fails.
    }
  }

  // The line graph follows the clicked country (or the global median when none is selected).
  useEffect(() => {
    fetchTrend(role, selected?.country_code);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [role, selected?.country_code]);

  // Refresh straight away when the person comes back to this tab.
  useEffect(() => {
    const onVisible = () => {
      if (autoUpdate && document.visibilityState === "visible") {
        fetchMap(role, yearsAhead, { background: true });
        fetchTrend(role, selected?.country_code);
      }
    };
    document.addEventListener("visibilitychange", onVisible);
    return () => document.removeEventListener("visibilitychange", onVisible);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [role, yearsAhead, selected?.country_code, autoUpdate]);

  // Auto-update: the server recomputes salaries from today's date and the latest market
  // data on every request, so re-asking on a timer keeps the page moving with time.
  useInterval(() => {
    fetchMap(role, yearsAhead, { background: true });
    fetchTrend(role, selected?.country_code);
  }, autoUpdate ? intervalMs : null);

  useEffect(() => writePref("salaryMap.auto", autoUpdate ? "on" : "off"), [autoUpdate]);
  useEffect(() => writePref("salaryMap.interval", intervalMs), [intervalMs]);

  // "Update now": fetch fresh numbers immediately and say honestly whether anything moved.
  async function handleUpdateNow() {
    const [changed] = await Promise.all([
      fetchMap(role, yearsAhead, { background: true, notify: true }),
      fetchTrend(role, selected?.country_code),
    ]);
    if (changed === null) return; // the error toast already explained
    if (changed > 0) {
      toast.success(`Updated: pay changed in ${changed} ${changed === 1 ? "country" : "countries"}.`);
    } else {
      toast.info("Already up to date. Numbers move when exchange rates and wage data refresh (about once a day).");
    }
  }

  // Turn LIVE on/off. Switching it on also checks the market straight away.
  function toggleLive() {
    const next = !autoUpdate;
    setAutoUpdate(next);
    if (next) {
      fetchMap(role, yearsAhead, { background: true });
      fetchTrend(role, selected?.country_code);
    }
  }

  const maxSalary = data ? Math.max(...data.points.map((p) => p.median_salary_usd)) : 1;
  const sortedPoints = data ? [...data.points].sort((a, b) => b[sortKey] - a[sortKey]) : [];
  const trendData = trend
    ? trend.series.map((p) => ({
        label: p.label,
        actual: p.kind !== "projected" ? p.salary_usd : null,
        projected: p.kind !== "past" ? p.salary_usd : null, // starts at "Today" so the two lines join up
      }))
    : [];
  const barData = data
    ? [...data.points]
        .sort((a, b) => b.median_salary_usd - a.median_salary_usd)
        .slice(0, 10)
        .map((p) => ({ country: p.country, salary: p.median_salary_usd }))
    : [];
  const usdShort = (v) => `$${Math.round(v / 1000)}k`;
  const chartTooltip = { borderRadius: 10, border: "1px solid rgba(255,255,255,0.15)", fontSize: 12, background: "#191C30", color: "#fff" };

  function handleDotClick(point) {
    setSelected((prev) => (prev?.country_code === point.country_code ? null : point));
  }

  // Clicking a table row selects that country on the map and scrolls up to it.
  function handleRowClick(point) {
    const alreadySelected = selected?.country_code === point.country_code;
    setSelected(alreadySelected ? null : point);
    if (!alreadySelected) {
      mapContainerElRef.current?.scrollIntoView({ behavior: "smooth", block: "center" });
    }
  }

  useEffect(() => {
    const node = mapContainerElRef.current;
    if (!node) return;

    const resize = () => {
      const width = node.offsetWidth;
      if (width > 0) {
        setMapSize((prev) => {
          const height = width * (450 / 800);
          if (Math.abs(prev.width - width) < 1) return prev; // no real change — skip update
          return { width, height };
        });
      }
    };

    resize();
    const observer = new ResizeObserver(resize);
    observer.observe(node);
    return () => observer.disconnect();
  }, [data]); // re-measure once the map card actually renders with data

  const selectedPos = selected ? project(selected.lon, selected.lat, mapSize.width, mapSize.height) : null;
  // Keep the card on-screen even when the country is near the map edge.
  const labelLeft = selectedPos
    ? Math.min(Math.max(selectedPos[0] - 100, 8), mapSize.width - 208)
    : 0;
  const labelBelow = selectedPos ? selectedPos[1] < 170 : false;

  return (
    <div className="space-y-6">
      {/* Search bar */}
      <Card>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            if (!inputRole.trim()) return;
            setRole(inputRole.trim());
          }}
          className="flex flex-wrap items-end gap-4"
        >
          <div className="flex-1 min-w-[200px]">
            <label className="mb-1.5 block text-xs font-medium text-ink-300">Job role</label>
            <input
              value={inputRole}
              onChange={(e) => setInputRole(e.target.value)}
              list="salary-role-options"
              className="w-full rounded-lg border border-white/15 bg-white/5 px-3 py-2 text-sm text-white outline-none placeholder:text-ink-400 focus:border-glow-400"
              placeholder="Type or pick a role, e.g. Data Scientist"
            />
            <datalist id="salary-role-options">
              {roleOptions.map((r) => (
                <option key={r} value={r} />
              ))}
            </datalist>
          </div>
          <Button type="submit" loading={loading}>See salary map</Button>
        </form>

        {/* Outlook: today's market or a projection into the future */}
        <div className="mt-4 flex flex-wrap items-center gap-2 border-t border-white/10 pt-4">
          <span className="mr-1 text-xs font-medium text-ink-300">Outlook</span>
          {OUTLOOKS.map(([years, label]) => (
            <button
              key={years}
              type="button"
              onClick={() => setYearsAhead(years)}
              aria-pressed={yearsAhead === years}
              className={`rounded-full border px-3 py-1 text-xs font-medium transition-colors ${
                yearsAhead === years
                  ? "border-glow-400 bg-glow-500/20 text-glow-200"
                  : "border-white/15 text-ink-300 hover:bg-white/10 hover:text-white"
              }`}
            >
              {label}
            </button>
          ))}
        </div>

        {/* Updates: refresh right now, or let the page keep itself current as time passes */}
        <div className="mt-4 flex flex-wrap items-center gap-3 border-t border-white/10 pt-4">
          <span className="text-xs font-medium text-ink-300">Updates</span>
          <button
            type="button"
            onClick={handleUpdateNow}
            disabled={refreshing || loading}
            className="flex items-center gap-1.5 rounded-lg border border-glow-400/60 bg-glow-500/15 px-3 py-1.5 text-xs font-medium text-glow-200 transition-colors hover:bg-glow-500/25 disabled:opacity-60"
          >
            <RefreshCw size={13} className={refreshing ? "animate-spin" : ""} />
            {refreshing ? "Updating…" : "Update now"}
          </button>
          <button
            type="button"
            role="switch"
            aria-checked={autoUpdate}
            onClick={toggleLive}
            className={`flex items-center gap-2 rounded-full border px-3 py-1 text-xs font-medium transition-colors ${
              autoUpdate
                ? "border-glow-400 bg-glow-500/20 text-glow-200"
                : "border-white/15 text-ink-300 hover:bg-white/10 hover:text-white"
            }`}
          >
            <span className={`h-2 w-2 rounded-full ${autoUpdate ? "bg-glow-400" : "bg-white/30"}`} />
            Auto-update {autoUpdate ? "on" : "off"}
          </button>
          <label className="flex items-center gap-1.5 text-xs text-ink-300">
            Every
            <select
              value={intervalMs}
              onChange={(e) => setIntervalMs(Number(e.target.value))}
              disabled={!autoUpdate}
              className="rounded-lg border border-white/15 bg-ink-900 px-2 py-1 text-xs text-white outline-none disabled:opacity-50"
            >
              {UPDATE_INTERVALS.map(([ms, label]) => (
                <option key={ms} value={ms}>{label}</option>
              ))}
            </select>
          </label>
          <LastUpdated timestamp={updatedAt} refreshing={refreshing} />
          <p className="w-full text-[11px] text-ink-400">
            Exchange rates and wage data refresh about once a day, so expect small moves rather than constant swings.
          </p>
        </div>
      </Card>

      {loading && !data ? (
        <Loader label="Mapping global salaries…" />
      ) : error && !data ? (
        <Card className="text-sm text-red-300">{error}</Card>
      ) : data ? (
        <>
          {/* Explanation banner — what this page shows, in plain language */}
          <Card className="flex items-start gap-3 border-glow-400/20 bg-glow-500/5">
            <Info size={18} className="mt-0.5 shrink-0 text-glow-300" />
            <p className="text-sm text-ink-200">
              This shows how much a <strong className="text-white">{data.role}</strong> typically earns in each
              country, how many of those jobs are remote, and how much demand there is for the role there.
              Bigger dots on the map = higher pay. Click any column heading below to sort the table by it.
              These are estimates built from 2025 developer-pay survey data and real wage growth, not exact
              figures: check the typical range and confidence shown for each country. The Outlook buttons above
              project pay 1 to 10 years into the future.
            </p>
          </Card>

          {/* Top-line summary numbers */}
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <Card className="flex items-center gap-3">
              <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-glow-500/15 text-glow-300">
                <DollarSign size={18} />
              </span>
              <div>
                <p className="text-xs text-ink-400">
                  {yearsAhead > 0 ? `Projected global median (${data.forecast_year}), USD / year` : "Global median salary, USD / year"}
                </p>
                <p className="font-display text-lg font-semibold text-white">{formatUsd(data.global_median_usd)}</p>
              </div>
            </Card>
            <Card className="flex items-center gap-3">
              <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-signal-500/15 text-signal-300">
                <Globe2 size={18} />
              </span>
              <div>
                <p className="text-xs text-ink-400">Countries compared</p>
                <p className="font-display text-lg font-semibold text-white">{data.points.length}</p>
              </div>
            </Card>
            <Card className="flex items-center gap-3">
              <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-glow-500/15 text-glow-300">
                <TrendingUp size={18} />
              </span>
              <div>
                <p className="text-xs text-ink-400">Highest-paying country</p>
                <p className="font-display text-lg font-semibold text-white">
                  {sortedPoints.length ? [...data.points].sort((a, b) => b.median_salary_usd - a.median_salary_usd)[0].country : "—"}
                </p>
              </div>
            </Card>
            <Card className="flex items-center gap-3">
              <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-signal-500/15 text-signal-300">
                <TrendingUp size={18} />
              </span>
              <div>
                <p className="text-xs text-ink-400">Market trend</p>
                <p className="font-display text-lg font-semibold text-white">
                  <span className={TREND_STYLE[data.market_trend] ?? ""}>{data.market_trend}</span>
                  <span className="ml-1.5 text-sm font-normal text-ink-300">{data.avg_growth_pct_yearly}% / year</span>
                </p>
              </div>
            </Card>
          </div>

          {/* Map */}
          <Card padded={false} className="overflow-hidden">
            <div className="flex items-center justify-between border-b border-white/10 p-5">
              <div>
                <p className="text-xs font-medium text-ink-400">
                  {data.role} · {yearsAhead > 0 ? `projected for ${data.forecast_year}` : `market as of ${formatAsOf(data.as_of)}`}
                </p>
                <p className="font-display text-lg font-semibold text-white">Where the pay is highest</p>
              </div>
              <div className="flex items-center gap-3">
                <LastUpdated timestamp={updatedAt} refreshing={refreshing} />
                {data.data_source !== "model" ? (
                  <span className="rounded-full bg-glow-500/15 px-2 py-0.5 text-[11px] font-medium text-glow-300">
                    Live · {data.live_countries} countries
                  </span>
                ) : (
                  <span className="rounded-full bg-white/10 px-2 py-0.5 text-[11px] text-ink-300">Model estimate</span>
                )}
                <Globe2 className="text-glow-400" size={20} />
              </div>
            </div>
            <div className="relative bg-ink-950/40" ref={mapContainerElRef}>
              <ComposableMap
                width={800}
                height={450}
                projection="geoEquirectangular"
                projectionConfig={{ scale: MAP_SCALE }}
                style={{ width: "100%", height: "auto" }}
              >
                <Geographies geography={GEO_URL}>
                  {({ geographies }) =>
                    geographies.map((geo) => (
                      <Geography key={geo.rsmKey} geography={geo} fill="#2A2E4A" stroke="#0A0D1C" strokeWidth={0.5} />
                    ))
                  }
                </Geographies>
                {data.points.map((p) => {
                  const radius = 4 + (p.median_salary_usd / maxSalary) * 14;
                  const isSelected = selected?.country_code === p.country_code;
                  return (
                    <Marker key={p.country_code} coordinates={[p.lon, p.lat]}>
                      <circle
                        r={radius}
                        fill={isSelected ? "#4A48E0" : "#1FE39C"}
                        fillOpacity={0.85}
                        stroke={isSelected ? "#C7CCFF" : "#0A0D1C"}
                        strokeWidth={isSelected ? 2.5 : 1}
                        style={{ cursor: "pointer" }}
                        onClick={() => handleDotClick(p)}
                      />
                    </Marker>
                  );
                })}
              </ComposableMap>

              {/* Detail card — positioned directly over the clicked dot on the map */}
              {selected && selectedPos ? (
                <div
                  className="absolute w-52 rounded-lg border border-glow-400/50 bg-ink-900/95 p-3 text-xs shadow-glow-lg backdrop-blur transition-all"
                  style={{
                    left: labelLeft,
                    top: labelBelow ? selectedPos[1] + 16 : undefined,
                    bottom: labelBelow ? undefined : mapSize.height - selectedPos[1] + 16,
                  }}
                >
                  <div className="mb-2 flex items-start justify-between gap-2">
                    <p className="font-display text-sm font-semibold text-white">{selected.country}</p>
                    <button
                      onClick={() => setSelected(null)}
                      aria-label="Close details"
                      className="shrink-0 text-ink-400 hover:text-white"
                    >
                      <X size={13} />
                    </button>
                  </div>
                  <div className="space-y-1.5">
                    <p className="px-1 text-[11px] text-ink-400">
                      Estimated range {formatUsd(selected.salary_low_usd ?? 0)}–{formatUsd(selected.salary_high_usd ?? 0)} per year · {selected.confidence} confidence
                      {selected.fx_change_pct ? ` · currency ${selected.fx_change_pct > 0 ? "+" : ""}${selected.fx_change_pct}% since mid-2025` : ""}
                    </p>
                    <div className="flex items-center justify-between rounded bg-white/5 px-2 py-1.5">
                      <span className="flex items-center gap-1 text-ink-300">
                        <DollarSign size={11} className="text-glow-300" /> Salary
                      </span>
                      <span className="font-semibold text-white">
                        {formatUsd(selected.median_salary_usd)}
                        <span className="ml-0.5 text-[10px] font-normal text-ink-400">/ year</span>
                      </span>
                    </div>
                    {showEstimates && (
                    <div className="flex items-center justify-between rounded bg-white/5 px-2 py-1.5">
                      <span className="flex items-center gap-1 text-ink-300">
                        <Wifi size={11} className="text-signal-300" /> Remote (est.)
                      </span>
                      <span className="font-semibold text-white">{selected.remote_share_pct}%</span>
                    </div>
                    )}
                    {showEstimates && (
                    <div className="flex items-center justify-between rounded bg-white/5 px-2 py-1.5">
                      <span className="flex items-center gap-1 text-ink-300">
                        <TrendingUp size={11} className="text-glow-300" /> Demand (est.)
                      </span>
                      <span className="font-semibold text-white">{selected.demand_index} / 1.0</span>
                    </div>
                    )}
                    <div className="flex items-center justify-between rounded bg-white/5 px-2 py-1.5">
                      <span className="flex items-center gap-1 text-ink-300">
                        <TrendingUp size={11} className="text-glow-300" /> Growth
                      </span>
                      <span className={`font-semibold ${TREND_STYLE[selected.trend] ?? "text-white"}`}>
                        {selected.growth_pct_yearly}% / yr
                      </span>
                    </div>
                    {yearsAhead > 0 && (
                      <div className="flex items-center justify-between rounded bg-white/5 px-2 py-1.5">
                        <span className="text-ink-300">Today</span>
                        <span className="font-semibold text-white">
                          {formatUsd(selected.current_salary_usd ?? 0)}
                          <span className="ml-0.5 text-[10px] font-normal text-ink-400">/ year</span>
                        </span>
                      </div>
                    )}
                  </div>
                  {/* small pointer triangle toward the dot */}
                  <div
                    className="absolute h-2.5 w-2.5 rotate-45 border border-glow-400/50 bg-ink-900"
                    style={{
                      left: Math.min(Math.max(selectedPos[0] - labelLeft - 5, 10), 190),
                      top: labelBelow ? -5 : undefined,
                      bottom: labelBelow ? undefined : -5,
                      borderTop: labelBelow ? "inherit" : "none",
                      borderLeft: labelBelow ? "inherit" : "none",
                      borderBottom: labelBelow ? "none" : "inherit",
                      borderRight: labelBelow ? "none" : "inherit",
                    }}
                  />
                </div>
              ) : (
                <div className="pointer-events-none absolute left-4 top-4 flex items-center gap-1.5 rounded-lg border border-white/10 bg-ink-900/80 px-3 py-2 text-xs text-ink-300 backdrop-blur">
                  <MousePointerClick size={13} className="text-glow-300" />
                  Click any dot to see its numbers
                </div>
              )}
            </div>
          </Card>

          {data.us_outlook && <OfficialOutlook outlook={data.us_outlook} />}

          {/* Graphs: salary over time + top-paying countries */}
          <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
            <Card>
              <div className="mb-3 flex items-start justify-between gap-2">
                <div>
                  <p className="text-xs font-medium text-ink-400">{trend?.country ?? "Global median"} · {data.role}</p>
                  <p className="font-display text-base font-semibold text-white">Salary: last 12 months and next 10 years</p>
                  <p className="mt-0.5 text-xs text-ink-400">
                    Click a country on the map or in the table to see its own line. The projection assumes today's growth
                    rate continues, so the further ahead, the less certain it is.
                  </p>
                </div>
                <LastUpdated timestamp={updatedAt} refreshing={refreshing} />
              </div>
              {trendData.length ? (
                <ResponsiveContainer width="100%" height={260}>
                  <LineChart data={trendData} margin={{ left: -5, right: 8 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.1)" vertical={false} />
                    <XAxis dataKey="label" tick={{ fontSize: 10, fill: "#9AA1BC" }} tickLine={false} axisLine={{ stroke: "rgba(255,255,255,0.15)" }} interval="preserveStartEnd" />
                    <YAxis tick={{ fontSize: 11, fill: "#9AA1BC" }} tickLine={false} axisLine={false} tickFormatter={usdShort} domain={["auto", "auto"]} />
                    <Tooltip contentStyle={chartTooltip} labelStyle={{ color: "#fff" }} formatter={(v) => formatUsd(v)} />
                    <Legend wrapperStyle={{ fontSize: 12, color: "#C7CCDC" }} />
                    <Line type="monotone" dataKey="actual" name="Past & today" stroke="#C7CCDC" strokeWidth={2} dot={false} connectNulls />
                    <Line type="monotone" dataKey="projected" name="Projected" stroke="#1FE39C" strokeWidth={2.5} strokeDasharray="5 4" dot={{ r: 2, fill: "#1FE39C" }} connectNulls />
                  </LineChart>
                </ResponsiveContainer>
              ) : (
                <Loader label="Loading salary history…" />
              )}
            </Card>

            <Card>
              <div className="mb-3">
                <p className="text-xs font-medium text-ink-400">{data.role} · {yearsAhead > 0 ? `projected for ${data.forecast_year}` : "today"}</p>
                <p className="font-display text-base font-semibold text-white">Top 10 highest-paying countries</p>
              </div>
              <ResponsiveContainer width="100%" height={260}>
                <BarChart data={barData} layout="vertical" margin={{ left: 10, right: 16 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.1)" horizontal={false} />
                  <XAxis type="number" tick={{ fontSize: 11, fill: "#9AA1BC" }} tickLine={false} axisLine={false} tickFormatter={usdShort} />
                  <YAxis type="category" dataKey="country" width={92} tick={{ fontSize: 11, fill: "#C7CCDC" }} tickLine={false} axisLine={false} />
                  <Tooltip contentStyle={chartTooltip} labelStyle={{ color: "#fff" }} cursor={{ fill: "rgba(255,255,255,0.05)" }} formatter={(v) => formatUsd(v)} />
                  <Bar dataKey="salary" name="Median salary" fill="#1FE39C" radius={[0, 4, 4, 0]} isAnimationActive />
                </BarChart>
              </ResponsiveContainer>
            </Card>
          </div>

          {/* Table with clear column explanations */}
          <Card padded={false}>
            <div className="border-b border-white/10 p-5">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <p className="font-display text-base font-semibold text-white">Country-by-country breakdown</p>
                <LiveToggle
                  on={autoUpdate}
                  onToggle={toggleLive}
                  refreshing={refreshing}
                  updatedAt={updatedAt}
                  intervalMs={intervalMs}
                />
              </div>
              <p className="mt-2 text-xs text-ink-300">
                {data.us_benchmark ? (
                  <>
                    <strong className="text-white">Real data:</strong> the United States figure is the official{" "}
                    {data.us_benchmark.vintage} {data.us_benchmark.statistic} wage for{" "}
                    <em>{data.us_benchmark.occupation}</em> from the US Bureau of Labor Statistics (
                    {data.us_benchmark.match === "closest" ? "closest official job category" : "direct match"}).
                    Other countries are that figure scaled by 2025 developer-pay ratios, so only the US row is an official
                    statistic.
                  </>
                ) : (
                  <>
                    <strong className="text-white">Estimate:</strong> no official wage statistic matches this job title, so
                    every figure here is a rough estimate. Try a standard title such as "Software Engineer" or "Accountant".
                  </>
                )}
              </p>
              <p className="mt-1 text-xs text-ink-400">
                Median salary = the middle value (half earn more, half earn less), in USD per year · Remote share = % of jobs
                that allow remote work · Demand index = how strong hiring demand is, from 0 (low) to 1 (high) ·
                Growth / year = estimated yearly pay growth for this role there (a formula, not measured) · Trend = Rising (3.5%+ a year),
                Stable, or Cooling (under 2%) · Estimated range = a rough band around the median (about ±25% where we have
                survey data, ±40% for rough estimates), not exact percentiles ·
                Confidence = High (live job data), Medium (2025 survey data) or Low (rough estimate) ·
                ▲/▼ = what changed at the latest update
              </p>
              <label className="mt-2 inline-flex cursor-pointer items-center gap-2 text-xs text-ink-300">
                <input
                  type="checkbox"
                  checked={showEstimates}
                  onChange={(e) => {
                    setShowEstimates(e.target.checked);
                    if (!e.target.checked && (sortKey === "remote_share_pct" || sortKey === "demand_index")) setSortKey("median_salary_usd");
                  }}
                />
                Also show the estimated columns (Remote share, Demand index). These are rough estimates, not real data.
              </label>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-white/10 text-left text-xs text-ink-400">
                    <th className="px-5 py-3 font-medium">Country</th>
                    {[
                      ["median_salary_usd", yearsAhead > 0 ? `Salary in ${data.forecast_year} (USD / yr)` : "Median salary (USD / yr)"],
                      ["growth_pct_yearly", "Growth / year"],
                      ["remote_share_pct", "Remote share"],
                      ["demand_index", "Demand index"],
                    ].filter(([key]) => showEstimates || (key !== "remote_share_pct" && key !== "demand_index")).map(([key, label]) => (
                      <th key={key} className="px-5 py-3 font-medium">
                        <button
                          className={`flex items-center gap-1 hover:text-white ${sortKey === key ? "text-glow-300" : ""}`}
                          onClick={() => setSortKey(key)}
                        >
                          {label} <ArrowUpDown size={12} />
                        </button>
                      </th>
                    ))}
                    <th className="px-5 py-3 font-medium">Trend</th>
                    <th className="px-5 py-3 font-medium">Estimated range / yr</th>
                    <th className="px-5 py-3 font-medium">Confidence</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-white/10">
                  {sortedPoints.map((p, i) => (
                    <tr
                      key={p.country_code}
                      onClick={() => handleRowClick(p)}
                      className={`cursor-pointer transition-colors hover:bg-white/5 ${
                        selected?.country_code === p.country_code ? "bg-glow-500/10" : i < 3 ? "bg-glow-500/5" : ""
                      }`}
                    >
                      <td className="px-5 py-3 font-medium text-white">
                        <span className={`mr-1.5 ${i < 3 ? "text-glow-300" : "text-ink-400"}`}>#{i + 1}</span>
                        {p.country}
                      </td>
                      <td className="px-5 py-3 text-ink-200">
                        {formatUsd(p.median_salary_usd)}
                        <Delta value={changes[p.country_code]?.median_salary_usd} money />
                        {yearsAhead > 0 && (
                          <span className="ml-1.5 text-xs text-glow-300">+{p.change_vs_today_pct}% vs today</span>
                        )}
                      </td>
                      <td className="px-5 py-3 text-ink-200">
                        {p.growth_pct_yearly}%<Delta value={changes[p.country_code]?.growth_pct_yearly} unit="%" digits={1} />
                      </td>
                      {showEstimates && (
                        <td className="px-5 py-3 text-ink-200">
                          {p.remote_share_pct}%<Delta value={changes[p.country_code]?.remote_share_pct} unit="%" digits={1} />
                        </td>
                      )}
                      {showEstimates && (
                        <td className="px-5 py-3 text-ink-200">
                          {p.demand_index}<Delta value={changes[p.country_code]?.demand_index} digits={2} />
                        </td>
                      )}
                      <td className={`px-5 py-3 font-medium ${TREND_STYLE[p.trend] ?? "text-ink-300"}`}>
                        {p.trend}
                        {changes[p.country_code]?.trend ? (
                          <span className="ml-1.5 text-xs font-normal text-ink-400">was {changes[p.country_code].trend}</span>
                        ) : null}
                      </td>
                      <td className="px-5 py-3 text-xs text-ink-300">
                        {formatUsd(p.salary_low_usd ?? 0)} – {formatUsd(p.salary_high_usd ?? 0)}
                        <Delta value={changes[p.country_code]?.salary_high_usd} money />
                      </td>
                      <td className="px-5 py-3 text-xs" title={p.basis}>
                        {p.confidence === "high" ? (
                          <span className="rounded-full bg-glow-500/15 px-2 py-0.5 text-glow-300">High</span>
                        ) : p.confidence === "medium" ? (
                          <span className="rounded-full bg-signal-500/15 px-2 py-0.5 text-signal-300">Medium</span>
                        ) : (
                          <span className="rounded-full bg-amber-500/15 px-2 py-0.5 text-amber-300">Low</span>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Card>
        </>
      ) : null}
    </div>
  );
}
