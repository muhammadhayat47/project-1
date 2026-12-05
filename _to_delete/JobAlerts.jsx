import { useEffect, useState } from "react";
import { Plus, Trash2, Power } from "lucide-react";
import { api } from "../api/client";
import { useToast } from "../context/ToastContext";
import useDocumentTitle from "../hooks/useDocumentTitle";
import Card from "../components/ui/Card";
import Button from "../components/ui/Button";
import Loader from "../components/ui/Loader";

export default function JobAlerts() {
  useDocumentTitle("Job Alerts");
  const toast = useToast();
  const [alerts, setAlerts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [formData, setFormData] = useState({
    role: "",
    location: "",
    min_salary: "",
    max_salary: "",
    keywords: "",
    frequency: "daily",
  });

  useEffect(() => {
    fetchAlerts();
  }, []);

  async function fetchAlerts() {
    setLoading(true);
    try {
      const { data } = await api.get("/api/job-alerts");
      setAlerts(data);
    } catch (err) {
      toast.error("Failed to fetch alerts");
    } finally {
      setLoading(false);
    }
  }

  async function handleCreateAlert(e) {
    e.preventDefault();
    if (!formData.role.trim()) {
      toast.error("Role is required");
      return;
    }

    try {
      const { data } = await api.post("/api/job-alerts/create", formData);
      setAlerts([data, ...alerts]);
      setFormData({
        role: "",
        location: "",
        min_salary: "",
        max_salary: "",
        keywords: "",
        frequency: "daily",
      });
      setShowForm(false);
      toast.success("Alert created successfully");
    } catch (err) {
      toast.error("Failed to create alert");
    }
  }

  async function handleToggleAlert(id, isActive) {
    try {
      await api.put(`/api/job-alerts/${id}/toggle`);
      setAlerts((prev) =>
        prev.map((a) => (a.id === id ? { ...a, is_active: !a.is_active } : a))
      );
      toast.success(isActive ? "Alert paused" : "Alert activated");
    } catch (err) {
      toast.error("Failed to toggle alert");
    }
  }

  async function handleDeleteAlert(id) {
    try {
      await api.delete(`/api/job-alerts/${id}`);
      setAlerts((prev) => prev.filter((a) => a.id !== id));
      toast.success("Alert deleted");
    } catch (err) {
      toast.error("Failed to delete alert");
    }
  }

  if (loading) return <Loader label="Loading alerts..." />;

  const activeAlerts = alerts.filter((a) => a.is_active).length;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="font-display text-2xl font-semibold text-white">
            Job Alerts
          </h2>
          <p className="mt-1 text-ink-300">
            {activeAlerts} active alert{activeAlerts !== 1 ? "s" : ""}
          </p>
        </div>
        <Button onClick={() => setShowForm(!showForm)} className="gap-2">
          <Plus size={16} /> New Alert
        </Button>
      </div>

      {showForm && (
        <Card className="border-glow-400/30 bg-glow-500/5 p-6">
          <h3 className="font-display text-lg font-semibold text-white mb-4">
            Create Job Alert
          </h3>
          <form onSubmit={handleCreateAlert} className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-ink-200 mb-1.5">
                  Role *
                </label>
                <input
                  type="text"
                  placeholder="e.g., Software Engineer"
                  value={formData.role}
                  onChange={(e) =>
                    setFormData({ ...formData, role: e.target.value })
                  }
                  className="w-full rounded-lg border border-white/15 bg-white/5 px-3 py-2 text-sm text-white outline-none placeholder:text-ink-400 focus:border-glow-400"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-ink-200 mb-1.5">
                  Location
                </label>
                <input
                  type="text"
                  placeholder="e.g., USA, Remote"
                  value={formData.location}
                  onChange={(e) =>
                    setFormData({ ...formData, location: e.target.value })
                  }
                  className="w-full rounded-lg border border-white/15 bg-white/5 px-3 py-2 text-sm text-white outline-none placeholder:text-ink-400 focus:border-glow-400"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-ink-200 mb-1.5">
                  Min Salary (USD)
                </label>
                <input
                  type="number"
                  placeholder="0"
                  value={formData.min_salary}
                  onChange={(e) =>
                    setFormData({ ...formData, min_salary: e.target.value })
                  }
                  className="w-full rounded-lg border border-white/15 bg-white/5 px-3 py-2 text-sm text-white outline-none placeholder:text-ink-400 focus:border-glow-400"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-ink-200 mb-1.5">
                  Max Salary (USD)
                </label>
                <input
                  type="number"
                  placeholder="999999"
                  value={formData.max_salary}
                  onChange={(e) =>
                    setFormData({ ...formData, max_salary: e.target.value })
                  }
                  className="w-full rounded-lg border border-white/15 bg-white/5 px-3 py-2 text-sm text-white outline-none placeholder:text-ink-400 focus:border-glow-400"
                />
              </div>
              <div className="md:col-span-2">
                <label className="block text-sm font-medium text-ink-200 mb-1.5">
                  Keywords (comma-separated)
                </label>
                <input
                  type="text"
                  placeholder="e.g., React, Node.js, AWS"
                  value={formData.keywords}
                  onChange={(e) =>
                    setFormData({ ...formData, keywords: e.target.value })
                  }
                  className="w-full rounded-lg border border-white/15 bg-white/5 px-3 py-2 text-sm text-white outline-none placeholder:text-ink-400 focus:border-glow-400"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-ink-200 mb-1.5">
                  Frequency
                </label>
                <select
                  value={formData.frequency}
                  onChange={(e) =>
                    setFormData({ ...formData, frequency: e.target.value })
                  }
                  className="w-full rounded-lg border border-white/15 bg-ink-800 px-3 py-2 text-sm text-white outline-none focus:border-glow-400 hover:border-white/25 transition"
                >
                  <option value="immediate">Immediate</option>
                  <option value="daily">Daily</option>
                  <option value="weekly">Weekly</option>
                </select>
              </div>
            </div>
            <div className="flex gap-2">
              <Button type="submit">Create Alert</Button>
              <Button
                type="button"
                variant="secondary"
                onClick={() => setShowForm(false)}
              >
                Cancel
              </Button>
            </div>
          </form>
        </Card>
      )}

      <div className="space-y-3">
        {alerts.length === 0 ? (
          <Card className="text-center py-12 text-ink-400">
            No alerts yet. Create one to get started!
          </Card>
        ) : (
          alerts.map((alert) => (
            <Card
              key={alert.id}
              className={`${
                alert.is_active ? "border-glow-400/30" : "border-white/10"
              }`}
            >
              <div className="flex items-start justify-between gap-4">
                <div className="flex-1">
                  <div className="flex items-center gap-2">
                    <h3 className="font-medium text-white">{alert.role}</h3>
                    {alert.location && (
                      <span className="text-sm text-ink-400">
                        • {alert.location}
                      </span>
                    )}
                    <span
                      className={`ml-auto inline-flex items-center gap-1 rounded-full px-2 py-1 text-xs font-medium ${
                        alert.is_active
                          ? "bg-glow-500/20 text-glow-300"
                          : "bg-ink-900/60 text-ink-400"
                      }`}
                    >
                      {alert.is_active ? "Active" : "Paused"} •{" "}
                      {alert.frequency}
                    </span>
                  </div>

                  <div className="mt-2 flex flex-wrap gap-3 text-sm text-ink-300">
                    {alert.min_salary && (
                      <span>Min: ${alert.min_salary.toLocaleString()}</span>
                    )}
                    {alert.max_salary && (
                      <span>Max: ${alert.max_salary.toLocaleString()}</span>
                    )}
                    {alert.keywords && (
                      <span>Keywords: {alert.keywords}</span>
                    )}
                  </div>
                </div>

                <div className="flex items-center gap-2 shrink-0">
                  <button
                    onClick={() => handleToggleAlert(alert.id, alert.is_active)}
                    className={`rounded-lg p-2 transition ${
                      alert.is_active
                        ? "text-glow-300 hover:bg-glow-500/20"
                        : "text-ink-400 hover:bg-white/10"
                    }`}
                  >
                    <Power size={18} />
                  </button>
                  <button
                    onClick={() => handleDeleteAlert(alert.id)}
                    className="rounded-lg p-2 text-ink-400 hover:bg-red-500/20 hover:text-red-300 transition"
                  >
                    <Trash2 size={18} />
                  </button>
                </div>
              </div>
            </Card>
          ))
        )}
      </div>
    </div>
  );
}
