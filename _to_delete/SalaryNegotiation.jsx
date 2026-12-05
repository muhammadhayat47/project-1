import { useState } from "react";
import { DollarSign, TrendingUp, AlertCircle, CheckCircle2 } from "lucide-react";
import { api } from "../api/client";
import useDocumentTitle from "../hooks/useDocumentTitle";
import Card from "../components/ui/Card";
import Button from "../components/ui/Button";
import Loader from "../components/ui/Loader";

export default function SalaryNegotiation() {
  useDocumentTitle("Salary Negotiation Guide");
  const [guide, setGuide] = useState(null);
  const [loading, setLoading] = useState(false);
  const [selectedRole, setSelectedRole] = useState("");
  const [selectedLocation, setSelectedLocation] = useState("");
  const [showCalculator, setShowCalculator] = useState(false);
  const [calcData, setCalcData] = useState({
    base_salary: 100000,
    stock_value: 50000,
    bonus_pct: 20,
  });
  const [calcResult, setCalcResult] = useState(null);

  const roles = [
    "Software Engineer",
    "Product Manager",
    "Data Scientist",
    "UX Designer",
  ];

  async function fetchGuide() {
    setLoading(true);
    try {
      const { data } = await api.get("/api/salary-negotiation/guide/" + selectedRole, {
        params: { location: selectedLocation },
      });
      setGuide(data);
    } catch (err) {
      console.error("Failed to fetch guide:", err);
    } finally {
      setLoading(false);
    }
  }

  async function calculateSalary() {
    try {
      const { data } = await api.get("/api/salary-negotiation/calculator", {
        params: calcData,
      });
      setCalcResult(data);
    } catch (err) {
      console.error("Failed to calculate salary:", err);
    }
  }

  return (
    <div className="space-y-6">
      <h2 className="font-display text-2xl font-semibold text-white">
        Salary Negotiation Guide
      </h2>

      {/* Role & Location Selection */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium text-ink-200 mb-2">
            Role
          </label>
          <input
            type="text"
            value={selectedRole}
            onChange={(e) => setSelectedRole(e.target.value)}
            placeholder="Enter role (e.g., Software Engineer, Product Manager)"
            className="w-full rounded-lg border border-white/15 bg-ink-800 px-3 py-2.5 text-sm text-white outline-none focus:border-glow-400 hover:border-white/25 transition placeholder-ink-400"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-ink-200 mb-2">
            Location
          </label>
          <input
            type="text"
            value={selectedLocation}
            onChange={(e) => setSelectedLocation(e.target.value)}
            placeholder="Enter location (e.g., USA, India, UK)"
            className="w-full rounded-lg border border-white/15 bg-ink-800 px-3 py-2.5 text-sm text-white outline-none focus:border-glow-400 hover:border-white/25 transition placeholder-ink-400"
          />
        </div>
      </div>

      <Button onClick={fetchGuide} className="w-full md:w-auto">
        Get Salary Guide
      </Button>

      {loading ? (
        <Loader label="Loading guide..." />
      ) : guide ? (
        <div className="space-y-6">
          {/* Salary Info */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <Card className="p-4">
              <div className="flex items-start justify-between">
                <div>
                  <p className="text-xs font-medium text-ink-400">Median Salary</p>
                  <p className="mt-2 font-display text-2xl font-semibold text-glow-300">
                    ${guide.median_salary.toLocaleString()}
                  </p>
                </div>
                <DollarSign size={20} className="text-glow-300" />
              </div>
            </Card>

            <Card className="p-4">
              <div className="flex items-start justify-between">
                <div>
                  <p className="text-xs font-medium text-ink-400">Typical range: low</p>
                  <p className="mt-2 font-display text-2xl font-semibold text-forecast-300">
                    ${guide.salary_range.low.toLocaleString()}
                  </p>
                </div>
              </div>
            </Card>

            <Card className="p-4">
              <div className="flex items-start justify-between">
                <div>
                  <p className="text-xs font-medium text-ink-400">Typical range: high</p>
                  <p className="mt-2 font-display text-2xl font-semibold text-signal-300">
                    ${guide.salary_range.high.toLocaleString()}
                  </p>
                </div>
              </div>
            </Card>
          </div>

          {/* Where these numbers come from, and how far to trust them */}
          <Card className="p-4 text-sm text-ink-300">
            <p>
              <strong className="text-white">Confidence: {guide.confidence}.</strong> {guide.basis}.
            </p>
            {guide.us_benchmark && (
              <p className="mt-1 text-xs text-ink-400">
                Real data: the US starting point is the official {guide.us_benchmark.vintage} {guide.us_benchmark.statistic} wage
                for <em>{guide.us_benchmark.occupation}</em> from the US Bureau of Labor Statistics
                ({guide.us_benchmark.match === "closest" ? "closest official job category" : "direct match"}).
              </p>
            )}
            {guide.note && <p className="mt-1 text-xs text-amber-300">{guide.note}</p>}
            <p className="mt-1 text-xs text-ink-400">
              The range is the typical spread around the median, not exact percentiles. These are base salaries, so bonuses
              and equity come on top.
            </p>
          </Card>

          {/* By Experience (only shown when real data exists) */}
          {Object.keys(guide.by_experience || {}).length > 0 && (
          <Card className="p-6">
            <h3 className="font-display text-lg font-semibold text-white mb-4">
              Salary by Experience Level
            </h3>
            <div className="space-y-3">
              {Object.entries(guide.by_experience).map(([level, salary]) => (
                <div
                  key={level}
                  className="flex items-center justify-between rounded-lg bg-white/5 p-3"
                >
                  <span className="capitalize font-medium text-white">
                    {level} Level
                  </span>
                  <span className="font-semibold text-glow-300">
                    ${salary.toLocaleString()}
                  </span>
                </div>
              ))}
            </div>
          </Card>
          )}

          {/* Negotiation Tips */}
          <Card className="border-glow-400/30 bg-glow-500/5 p-6">
            <h3 className="font-display text-lg font-semibold text-white mb-4">
              Negotiation Tips
            </h3>
            <ul className="space-y-2">
              {guide.negotiation_tips.map((tip, idx) => (
                <li key={idx} className="flex gap-3 text-sm text-ink-300">
                  <CheckCircle2 size={16} className="shrink-0 text-glow-300 mt-0.5" />
                  <span>{tip}</span>
                </li>
              ))}
            </ul>
          </Card>

          {/* Benefits to Negotiate */}
          <Card className="border-forecast-400/30 bg-forecast-500/5 p-6">
            <h3 className="font-display text-lg font-semibold text-white mb-4">
              Benefits to Negotiate
            </h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
              {guide.benefits_to_negotiate.map((benefit, idx) => (
                <div
                  key={idx}
                  className="rounded-lg bg-white/5 p-3 text-sm text-ink-300"
                >
                  • {benefit}
                </div>
              ))}
            </div>
          </Card>

          {/* Red Flags */}
          <Card className="border-red-400/30 bg-red-500/5 p-6">
            <h3 className="font-display text-lg font-semibold text-white mb-4 flex items-center gap-2">
              <AlertCircle size={18} className="text-red-300" />
              Red Flags
            </h3>
            <ul className="space-y-2">
              {guide.red_flags.map((flag, idx) => (
                <li key={idx} className="flex gap-3 text-sm text-ink-300">
                  <span className="shrink-0 text-red-300">⚠</span>
                  <span>{flag}</span>
                </li>
              ))}
            </ul>
          </Card>

          {/* Scripts */}
          <Card className="border-signal-400/30 bg-signal-500/5 p-6">
            <h3 className="font-display text-lg font-semibold text-white mb-4">
              Negotiation Scripts
            </h3>
            <div className="space-y-4">
              {guide.scripts.map((script, idx) => (
                <div
                  key={idx}
                  className="rounded-lg bg-white/5 p-4 border border-white/10"
                >
                  <p className="text-sm font-semibold text-signal-300 mb-2">
                    {script.scenario}
                  </p>
                  <p className="text-sm text-ink-300 italic">
                    "{script.script}"
                  </p>
                </div>
              ))}
            </div>
          </Card>
        </div>
      ) : null}

      {/* Salary Calculator */}
      <Card className="border-glow-400/30 bg-glow-500/5 p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="font-display text-lg font-semibold text-white">
            Compensation Calculator
          </h3>
          <Button
            onClick={() => setShowCalculator(!showCalculator)}
            variant="secondary"
            size="sm"
          >
            {showCalculator ? "Hide" : "Show"}
          </Button>
        </div>

        {showCalculator && (
          <div className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div>
                <label className="block text-sm font-medium text-ink-200 mb-1.5">
                  Base Salary
                </label>
                <input
                  type="number"
                  value={calcData.base_salary}
                  onChange={(e) =>
                    setCalcData({
                      ...calcData,
                      base_salary: parseFloat(e.target.value),
                    })
                  }
                  className="w-full rounded-lg border border-white/15 bg-ink-800 px-3 py-2 text-sm text-white outline-none focus:border-glow-400 hover:border-white/25 transition"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-ink-200 mb-1.5">
                  Stock/Equity Value
                </label>
                <input
                  type="number"
                  value={calcData.stock_value}
                  onChange={(e) =>
                    setCalcData({
                      ...calcData,
                      stock_value: parseFloat(e.target.value),
                    })
                  }
                  className="w-full rounded-lg border border-white/15 bg-ink-800 px-3 py-2 text-sm text-white outline-none focus:border-glow-400 hover:border-white/25 transition"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-ink-200 mb-1.5">
                  Bonus %
                </label>
                <input
                  type="number"
                  value={calcData.bonus_pct}
                  onChange={(e) =>
                    setCalcData({
                      ...calcData,
                      bonus_pct: parseFloat(e.target.value),
                    })
                  }
                  className="w-full rounded-lg border border-white/15 bg-ink-800 px-3 py-2 text-sm text-white outline-none focus:border-glow-400 hover:border-white/25 transition"
                />
              </div>
            </div>

            <Button onClick={calculateSalary} className="w-full">
              Calculate Total Compensation
            </Button>

            {calcResult && (
              <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mt-4">
                <div className="rounded-lg bg-white/10 p-3 text-center">
                  <p className="text-xs text-ink-400">Total Annual</p>
                  <p className="mt-1 font-semibold text-glow-300">
                    ${calcResult.total_annual_compensation.toLocaleString()}
                  </p>
                </div>

                <div className="rounded-lg bg-white/10 p-3 text-center">
                  <p className="text-xs text-ink-400">Monthly Gross</p>
                  <p className="mt-1 font-semibold text-forecast-300">
                    ${calcResult.monthly_gross.toLocaleString(undefined, {
                      maximumFractionDigits: 0,
                    })}
                  </p>
                </div>

                <div className="rounded-lg bg-white/10 p-3 text-center">
                  <p className="text-xs text-ink-400">Hourly Rate</p>
                  <p className="mt-1 font-semibold text-signal-300">
                    ${calcResult.hourly_rate.toLocaleString(undefined, {
                      maximumFractionDigits: 0,
                    })}
                  </p>
                </div>

                <div className="rounded-lg bg-white/10 p-3 text-center">
                  <p className="text-xs text-ink-400">Base %</p>
                  <p className="mt-1 font-semibold text-ink-200">
                    {(
                      (calcResult.base_salary /
                        calcResult.total_annual_compensation) *
                      100
                    ).toFixed(0)}
                    %
                  </p>
                </div>
              </div>
            )}
          </div>
        )}
      </Card>
    </div>
  );
}
