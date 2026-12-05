import { useEffect, useState } from "react";
import { BarChart3, TrendingUp, Calendar, DollarSign, Clock, Briefcase } from "lucide-react";
import { api } from "../api/client";
import { useToast } from "../context/ToastContext";
import useDocumentTitle from "../hooks/useDocumentTitle";
import Card from "../components/ui/Card";
import Button from "../components/ui/Button";
import Badge from "../components/ui/Badge";
import Loader from "../components/ui/Loader";

export default function ApplicationTracker() {
  useDocumentTitle("Application Tracker");
  const toast = useToast();
  const [applications, setApplications] = useState([]);
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState("all");
  const [sortBy, setSortBy] = useState("created_at");
  const [darkMode] = useState(true);

  useEffect(() => {
    fetchData();
  }, [filter, sortBy]);

  async function fetchData() {
    setLoading(true);
    try {
      const [appsRes, analyticsRes] = await Promise.all([
        api.get("/api/application-tracker/all", {
          params: { status: filter === "all" ? null : filter, sort_by: sortBy },
        }),
        api.get("/api/application-tracker/analytics"),
      ]);
      setApplications(appsRes.data);
      setAnalytics(analyticsRes.data);
    } catch (err) {
      toast.error("Failed to fetch applications");
    } finally {
      setLoading(false);
    }
  }

  async function updateApplicationStatus(appId, newStatus) {
    try {
      const { data } = await api.put(`/api/application-tracker/${appId}`, {
        status: newStatus,
      });
      setApplications((prev) =>
        prev.map((a) => (a.id === appId ? data : a))
      );
      toast.success("Application updated");
    } catch (err) {
      toast.error("Failed to update application");
    }
  }

  const getStatusColor = (status) => {
    switch (status) {
      case "applied":
        return "forecast";
      case "interviewing":
        return "glow";
      case "offered":
        return "signal";
      case "rejected":
        return "neutral";
      default:
        return "neutral";
    }
  };

  const statuses = ["all", "applied", "interviewing", "offered", "rejected"];

  if (loading) return <Loader label="Loading applications..." />;

  return (
    <div className="space-y-6 bg-gradient-to-br from-ink-950 via-ink-900 to-ink-950 min-h-screen p-6 rounded-lg">
      {/* Analytics Cards */}
      {analytics && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <Card className="p-4 bg-gradient-to-br from-ink-800 to-ink-850 border border-white/10">
            <div className="flex items-start justify-between">
              <div>
                <p className="text-xs font-medium text-ink-300">Total Applications</p>
                <p className="mt-2 font-display text-2xl font-semibold text-white">
                  {analytics.total_applications}
                </p>
              </div>
              <BarChart3 size={20} className="text-glow-300" />
            </div>
          </Card>

          <Card className="p-4 bg-gradient-to-br from-ink-800 to-ink-850 border border-white/10">
            <div className="flex items-start justify-between">
              <div>
                <p className="text-xs font-medium text-ink-300">Success Rate</p>
                <p className="mt-2 font-display text-2xl font-semibold text-forecast-300">
                  {analytics.success_rate_pct.toFixed(1)}%
                </p>
              </div>
              <TrendingUp size={20} className="text-forecast-300" />
            </div>
          </Card>

          <Card className="p-4 bg-gradient-to-br from-ink-800 to-ink-850 border border-white/10">
            <div className="flex items-start justify-between">
              <div>
                <p className="text-xs font-medium text-ink-300">Interviewing</p>
                <p className="mt-2 font-display text-2xl font-semibold text-glow-300">
                  {analytics.applications_interviewing}
                </p>
              </div>
              <Calendar size={20} className="text-glow-300" />
            </div>
          </Card>

          <Card className="p-4 bg-gradient-to-br from-ink-800 to-ink-850 border border-white/10">
            <div className="flex items-start justify-between">
              <div>
                <p className="text-xs font-medium text-ink-300">Avg Time to Interview</p>
                <p className="mt-2 font-display text-2xl font-semibold text-signal-300">
                  {analytics.avg_time_to_interview_days.toFixed(0)}d
                </p>
              </div>
              <DollarSign size={20} className="text-signal-300" />
            </div>
          </Card>
        </div>
      )}

      {/* Filters */}
      <div className="flex flex-wrap gap-2">
        {statuses.map((status) => (
          <button
            key={status}
            onClick={() => setFilter(status)}
            className={`rounded-lg px-3 py-1.5 text-sm font-medium transition ${
              filter === status
                ? "bg-glow-500 text-ink-950"
                : "bg-ink-800 text-ink-200 hover:bg-ink-700 border border-white/10"
            }`}
          >
            {status === "all" ? "All" : status.charAt(0).toUpperCase() + status.slice(1)}
          </button>
        ))}
      </div>

      {/* Sort */}
      <div className="flex gap-2">
        <label className="text-sm text-ink-200">Sort by:</label>
        <select
          value={sortBy}
          onChange={(e) => setSortBy(e.target.value)}
          className="rounded-lg border border-white/15 bg-ink-800 px-3 py-1.5 text-sm text-white outline-none focus:border-glow-400"
        >
          <option value="created_at">Most Recent</option>
          <option value="applied_date">Applied Date</option>
          <option value="interview_date">Interview Date</option>
          <option value="salary">Salary</option>
        </select>
      </div>

      {/* Applications List */}
      <div className="space-y-3">
        {applications.length === 0 ? (
          <Card className="text-center py-12 text-ink-300 bg-ink-800 border border-white/10">
            No applications yet
          </Card>
        ) : (
          applications.map((app) => (
            <Card
              key={app.id}
              className="p-4 hover:border-glow-400/40 transition bg-gradient-to-r from-ink-800 to-ink-850 border border-white/10"
            >
              <div className="flex items-start justify-between gap-4">
                <div className="flex-1">
                  <div className="flex items-center gap-3">
                    <div>
                      <h3 className="font-medium text-white">{app.job_title}</h3>
                      <p className="text-sm text-ink-300">{app.company}</p>
                    </div>
                  </div>

                  <div className="mt-3 flex flex-wrap gap-2">
                    <Badge tone={getStatusColor(app.status)}>
                      {app.status.charAt(0).toUpperCase() + app.status.slice(1)}
                    </Badge>
                    {app.location && (
                      <Badge tone="neutral">{app.location}</Badge>
                    )}
                    <Badge tone="neutral">
                      {(app.match_score * 100).toFixed(0)}% match
                    </Badge>
                  </div>

                  <div className="mt-3 flex flex-wrap gap-4 text-xs text-ink-300">
                    {app.applied_date && (
                      <div className="flex items-center gap-1">
                        <Briefcase size={14} className="text-forecast-300" />
                        <span>Applied: {new Date(app.applied_date).toLocaleDateString()}</span>
                      </div>
                    )}
                    {app.interview_date && (
                      <div className="flex items-center gap-1">
                        <Clock size={14} className="text-glow-300" />
                        <span>Interview: {new Date(app.interview_date).toLocaleDateString()}</span>
                      </div>
                    )}
                    {app.salary_offered && (
                      <div className="flex items-center gap-1">
                        <DollarSign size={14} className="text-signal-300" />
                        <span className="font-medium text-signal-300">${app.salary_offered.toLocaleString()}</span>
                      </div>
                    )}
                  </div>

                  {app.notes && (
                    <p className="mt-2 text-sm text-ink-300">Notes: {app.notes}</p>
                  )}
                </div>

                <div className="flex gap-2 shrink-0">
                  <select
                    value={app.status}
                    onChange={(e) => updateApplicationStatus(app.id, e.target.value)}
                    className="rounded-lg border border-white/15 bg-ink-800 px-2 py-1 text-xs text-white outline-none focus:border-glow-400"
                  >
                    <option value="applied">Applied</option>
                    <option value="interviewing">Interviewing</option>
                    <option value="offered">Offered</option>
                    <option value="rejected">Rejected</option>
                  </select>
                </div>
              </div>
            </Card>
          ))
        )}
      </div>
    </div>
  );
}
