import { useEffect, useState } from "react";
import { Bell, X, CheckCircle2, AlertCircle, Info } from "lucide-react";
import { api } from "../api/client";
import useDocumentTitle from "../hooks/useDocumentTitle";
import Card from "../components/ui/Card";
import Button from "../components/ui/Button";
import Loader from "../components/ui/Loader";

export default function Notifications() {
  useDocumentTitle("Notifications");
  const [notifications, setNotifications] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState("all"); // all | unread

  useEffect(() => {
    fetchNotifications();
  }, [filter]);

  async function fetchNotifications() {
    setLoading(true);
    try {
      const { data } = await api.get("/api/notifications", {
        params: { unread_only: filter === "unread" },
      });
      setNotifications(data);
    } catch (err) {
      console.error("Failed to fetch notifications:", err);
    } finally {
      setLoading(false);
    }
  }

  async function markAsRead(id) {
    try {
      await api.put(`/api/notifications/${id}/read`);
      setNotifications((prev) =>
        prev.map((n) => (n.id === id ? { ...n, is_read: true } : n))
      );
    } catch (err) {
      console.error("Failed to mark as read:", err);
    }
  }

  async function markAllAsRead() {
    try {
      await api.put("/api/notifications/read-all");
      setNotifications((prev) => prev.map((n) => ({ ...n, is_read: true })));
    } catch (err) {
      console.error("Failed to mark all as read:", err);
    }
  }

  async function deleteNotification(id) {
    try {
      await api.delete(`/api/notifications/${id}`);
      setNotifications((prev) => prev.filter((n) => n.id !== id));
    } catch (err) {
      console.error("Failed to delete notification:", err);
    }
  }

  const getIcon = (type) => {
    const iconProps = { size: 18, className: "shrink-0" };
    switch (type) {
      case "job_match":
        return <AlertCircle {...iconProps} className="text-glow-300" />;
      case "application_update":
        return <CheckCircle2 {...iconProps} className="text-forecast-300" />;
      case "alert":
        return <Bell {...iconProps} className="text-signal-300" />;
      default:
        return <Info {...iconProps} className="text-ink-400" />;
    }
  };

  const getBgColor = (type, isRead) => {
    if (isRead) return "bg-ink-900/40";
    switch (type) {
      case "job_match":
        return "bg-glow-500/10";
      case "application_update":
        return "bg-forecast-500/10";
      case "alert":
        return "bg-signal-500/10";
      default:
        return "bg-ink-900/60";
    }
  };

  if (loading) return <Loader label="Loading notifications..." />;

  const unreadCount = notifications.filter((n) => !n.is_read).length;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="font-display text-2xl font-semibold text-white">
            Notifications
          </h2>
          <p className="mt-1 text-ink-300">
            {unreadCount > 0 ? `${unreadCount} unread` : "All caught up!"}
          </p>
        </div>
        {unreadCount > 0 && (
          <Button onClick={markAllAsRead} variant="secondary" size="sm">
            Mark all as read
          </Button>
        )}
      </div>

      <div className="flex gap-2">
        <button
          onClick={() => setFilter("all")}
          className={`rounded-lg px-4 py-2 text-sm font-medium transition ${
            filter === "all"
              ? "bg-glow-500 text-ink-950"
              : "bg-white/10 text-ink-200 hover:bg-white/15"
          }`}
        >
          All
        </button>
        <button
          onClick={() => setFilter("unread")}
          className={`rounded-lg px-4 py-2 text-sm font-medium transition ${
            filter === "unread"
              ? "bg-glow-500 text-ink-950"
              : "bg-white/10 text-ink-200 hover:bg-white/15"
          }`}
        >
          Unread ({unreadCount})
        </button>
      </div>

      <div className="space-y-3">
        {notifications.length === 0 ? (
          <Card className="text-center py-12 text-ink-400">
            No notifications yet
          </Card>
        ) : (
          notifications.map((notif) => (
            <Card
              key={notif.id}
              className={`flex items-start justify-between gap-4 ${getBgColor(
                notif.type,
                notif.is_read
              )} border ${notif.is_read ? "border-white/5" : "border-white/10"}`}
            >
              <div className="flex gap-3 flex-1 min-w-0">
                {getIcon(notif.type)}
                <div className="flex-1 min-w-0">
                  <p className="font-medium text-white">{notif.title}</p>
                  <p className="mt-1 text-sm text-ink-300">{notif.message}</p>
                  <p className="mt-2 text-xs text-ink-400">
                    {new Date(notif.created_at).toLocaleDateString()}
                  </p>
                </div>
              </div>
              <div className="flex items-center gap-2 shrink-0">
                {!notif.is_read && (
                  <button
                    onClick={() => markAsRead(notif.id)}
                    className="rounded-lg px-2 py-1 text-xs font-medium text-glow-300 hover:bg-white/10"
                  >
                    Mark read
                  </button>
                )}
                <button
                  onClick={() => deleteNotification(notif.id)}
                  className="rounded-lg p-1 text-ink-400 hover:bg-white/10 hover:text-white"
                >
                  <X size={16} />
                </button>
              </div>
            </Card>
          ))
        )}
      </div>
    </div>
  );
}
