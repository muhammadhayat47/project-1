import { useEffect, useState } from "react";
import {
  SendHorizonal,
  Search,
  Sparkles,
  Copy,
  ExternalLink,
  MapPin,
  Building2,
  Clock,
  BookmarkPlus,
  DollarSign,
  ListChecks,
} from "lucide-react";
import { api, apiErrorMessage } from "../api/client";
import { useAuth } from "../context/AuthContext";
import { useAuthModal } from "../context/AuthModalContext";
import { useResume } from "../context/ResumeContext";
import { useToast } from "../context/ToastContext";
import Card from "../components/ui/Card";
import Button from "../components/ui/Button";
import Badge from "../components/ui/Badge";
import FileDropzone from "../components/ui/FileDropzone";
import Loader from "../components/ui/Loader";
import useDocumentTitle from "../hooks/useDocumentTitle";

const TONES = [
  { id: "professional", label: "Professional" },
  { id: "enthusiastic", label: "Enthusiastic" },
  { id: "concise", label: "Concise" },
];

const STATUS_TONE = { queued: "neutral", drafted: "signal", applied: "forecast", skipped: "medium" };

function scoreTone(score) {
  if (score == null) return "neutral";
  if (score >= 70) return "forecast";
  if (score >= 40) return "medium";
  return "neutral";
}

function postedLabel(days) {
  if (days == null) return "";
  return days === 0 ? "Today" : `${days}d ago`;
}

const inputClass =
  "w-full rounded-lg border border-white/15 bg-white/5 px-3 py-2.5 text-sm text-white outline-none placeholder:text-ink-400 focus:border-glow-400";

export default function AutoApply() {
  useDocumentTitle("Auto-Apply");
  const toast = useToast();
  const { user, isAuthenticated } = useAuth();
  const { openLogin } = useAuthModal();
  const { resumeText, resumeFileName, setResume, clearResume } = useResume();

  const [targetRole, setTargetRole] = useState(user?.target_role || "Data Scientist");
  const [targetLocation, setTargetLocation] = useState(user?.target_location || "");
  const [remoteOnly, setRemoteOnly] = useState(false);
  const [maxResults, setMaxResults] = useState(12);

  const [uploading, setUploading] = useState(false);
  const [matching, setMatching] = useState(false);
  const [matchResult, setMatchResult] = useState(null);
  const [error, setError] = useState("");

  // The job whose cover letter is open: { job, tone, loading, result, error }
  const [draft, setDraft] = useState(null);
  const [savingId, setSavingId] = useState(null);

  const [queue, setQueue] = useState([]);
  const [queueLoading, setQueueLoading] = useState(false);
  const [queueError, setQueueError] = useState("");
  const [updatingId, setUpdatingId] = useState(null);

  async function loadQueue() {
    setQueueLoading(true);
    setQueueError("");
    try {
      const { data } = await api.get("/api/autoapply/queue");
      setQueue(data.queue);
    } catch (err) {
      setQueueError(apiErrorMessage(err, "Couldn't load your application queue."));
    } finally {
      setQueueLoading(false);
    }
  }

  useEffect(() => {
    if (isAuthenticated) {
      loadQueue();
    } else {
      setQueue([]);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [isAuthenticated]);

  async function handleFile(file) {
    setUploading(true);
    setError("");
    try {
      const formData = new FormData();
      formData.append("file", file);
      const { data } = await api.post("/api/skillgap/upload-resume", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      setResume(data.resume_text, file.name, data.extracted_skills);
      toast.success(`Resume read — found ${data.extracted_skills.length} skills.`);
    } catch (err) {
      const msg = apiErrorMessage(err, "Couldn't read that file.");
      setError(msg);
      toast.error(msg);
    } finally {
      setUploading(false);
    }
  }

  async function handleMatch(e) {
    e.preventDefault();
    if (!targetRole.trim()) return;
    setMatching(true);
    setError("");
    setDraft(null);
    try {
      const { data } = await api.post("/api/autoapply/match", {
        resume_text: resumeText,
        target_role: targetRole,
        target_location: targetLocation.trim() || null,
        remote_only: remoteOnly,
        max_results: maxResults,
      });
      setMatchResult(data);
    } catch (err) {
      const msg = apiErrorMessage(err);
      setError(msg);
      toast.error(msg);
    } finally {
      setMatching(false);
    }
  }

  async function runDraft(job, tone) {
    if (!resumeText.trim()) {
      toast.info("Add your resume first so the cover letter can be tailored to you.");
      return;
    }
    setDraft({ job, tone, loading: true, result: null, error: "" });
    try {
      const { data } = await api.post("/api/autoapply/draft", { job, resume_text: resumeText, tone });
      setDraft((prev) =>
        prev && prev.job.id === job.id && prev.tone === tone ? { job, tone, loading: false, result: data, error: "" } : prev
      );
      if (isAuthenticated) loadQueue();
    } catch (err) {
      const msg = apiErrorMessage(err);
      setDraft((prev) =>
        prev && prev.job.id === job.id && prev.tone === tone ? { job, tone, loading: false, result: null, error: msg } : prev
      );
      toast.error(msg);
    }
  }

  async function copyLetter() {
    if (!draft?.result) return;
    try {
      await navigator.clipboard.writeText(draft.result.cover_letter);
      toast.success("Cover letter copied.");
    } catch {
      toast.error("Couldn't copy automatically — select the text and copy it manually.");
    }
  }

  async function saveToQueue(job) {
    if (!isAuthenticated) {
      toast.info("Log in to save jobs to your application queue.");
      openLogin();
      return;
    }
    setSavingId(job.id);
    try {
      const { data } = await api.post("/api/autoapply/queue", job);
      toast.success(data.already_saved ? "That job is already in your queue." : "Saved to your queue.");
      loadQueue();
    } catch (err) {
      toast.error(apiErrorMessage(err));
    } finally {
      setSavingId(null);
    }
  }

  async function updateStatus(id, status) {
    setUpdatingId(id);
    try {
      await api.patch(`/api/autoapply/queue/${id}`, null, { params: { status_value: status } });
      setQueue((prev) => prev.map((item) => (item.id === id ? { ...item, status } : item)));
    } catch (err) {
      toast.error(apiErrorMessage(err));
    } finally {
      setUpdatingId(null);
    }
  }

  return (
    <div className="space-y-6">
      {/* 1. Resume + search criteria */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <Card>
          <p className="mb-3 text-sm font-medium text-ink-200">1. Your resume</p>
          {uploading ? (
            <Loader label="Reading your resume…" />
          ) : (
            <FileDropzone onFile={handleFile} fileName={resumeFileName} onClear={clearResume} />
          )}
          <p className="mt-3 text-xs text-ink-400">
            Or paste resume text directly below. It ranks the jobs and tailors your cover letters.
          </p>
          <textarea
            value={resumeText}
            onChange={(e) => setResume(e.target.value, resumeFileName || "pasted-resume.txt", [])}
            rows={6}
            placeholder="Paste your resume text here…"
            className="mt-2 w-full rounded-lg border border-white/15 bg-white/5 p-3 text-sm text-white outline-none placeholder:text-ink-400 focus:border-glow-400"
          />
        </Card>

        <Card>
          <p className="mb-3 text-sm font-medium text-ink-200">2. What are you looking for?</p>
          <form onSubmit={handleMatch} className="space-y-4">
            <div>
              <label className="mb-1.5 block text-xs font-medium text-ink-300">Target role</label>
              <input
                required
                value={targetRole}
                onChange={(e) => setTargetRole(e.target.value)}
                placeholder="e.g. Backend Developer"
                className={inputClass}
              />
            </div>
            <div>
              <label className="mb-1.5 flex items-center gap-1 text-xs font-medium text-ink-300">
                <MapPin size={12} /> Location (optional)
              </label>
              <input
                value={targetLocation}
                onChange={(e) => setTargetLocation(e.target.value)}
                placeholder="e.g. Pakistan, London, Remote"
                className={inputClass}
              />
            </div>
            <label className="flex cursor-pointer items-center gap-2 text-sm text-ink-200">
              <input
                type="checkbox"
                checked={remoteOnly}
                onChange={(e) => setRemoteOnly(e.target.checked)}
                className="h-4 w-4 accent-glow-500"
              />
              Remote jobs only
            </label>
            <div>
              <label className="mb-1.5 block text-xs font-medium text-ink-300">Number of jobs to show: {maxResults}</label>
              <input
                type="range"
                min={3}
                max={30}
                value={maxResults}
                onChange={(e) => setMaxResults(Number(e.target.value))}
                className="w-full max-w-xs accent-glow-500"
              />
            </div>
            <Button type="submit" loading={matching}>
              <Search size={16} /> Find matching jobs
            </Button>
          </form>
        </Card>
      </div>

      {error && !matchResult && <Card className="text-sm text-red-300">{error}</Card>}

      {/* 2. Matched jobs */}
      {matchResult && (
        <div className="space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h3 className="font-display text-base font-semibold text-white">
              {matchResult.jobs.length} {matchResult.jobs.length === 1 ? "job" : "jobs"} for {matchResult.query_role}
              <span className="ml-2 font-normal text-ink-400">· {matchResult.total_considered} considered</span>
            </h3>
            <div className="flex items-center gap-2">
              {matchResult.data_source === "live" && <Badge tone="forecast">Live job boards</Badge>}
              {matchResult.data_source === "demo" && <Badge tone="neutral">Sample listings</Badge>}
              {matchResult.fetched_at && (
                <span className="text-xs text-ink-400">
                  Updated {new Date(matchResult.fetched_at).toLocaleString()}
                </span>
              )}
            </div>
          </div>

          {matchResult.data_source === "live" && matchResult.sources.length > 0 && (
            <p className="text-xs text-ink-400">Live listings via {matchResult.sources.join(", ")}.</p>
          )}
          {matchResult.data_source === "demo" && (
            <Card className="border-amber-400/20 bg-amber-500/5 text-sm text-ink-200">
              These are built-in sample listings, so their posting links are illustrative only. They are shown for offline
              demos; live job boards are not being used.
            </Card>
          )}
          {matchResult.notice && <Card className="text-sm text-ink-200">{matchResult.notice}</Card>}

          {matchResult.jobs.length === 0 && (
            <Card className="text-sm text-ink-300">
              No jobs matched this search. Try a broader role, a different location, or turn off "Remote jobs only".
            </Card>
          )}

          {matchResult.jobs.map((job) => {
            const open = draft?.job.id === job.id;
            return (
              <Card key={job.id} className="space-y-4">
                <div className="flex flex-wrap items-start justify-between gap-3">
                  <div className="min-w-0">
                    <p className="font-display text-base font-semibold text-white">{job.title}</p>
                    <p className="mt-1 flex flex-wrap gap-x-4 gap-y-1 text-xs text-ink-300">
                      <span className="flex items-center gap-1"><Building2 size={12} /> {job.company}</span>
                      <span className="flex items-center gap-1">
                        <MapPin size={12} /> {job.location}{job.remote ? " · Remote" : ""}
                      </span>
                      {job.posted_days_ago != null && (
                        <span className="flex items-center gap-1"><Clock size={12} /> {postedLabel(job.posted_days_ago)}</span>
                      )}
                      {job.salary_usd != null && (
                        <span className="flex items-center gap-1">
                          <DollarSign size={12} /> {Math.round(job.salary_usd).toLocaleString()} / yr
                        </span>
                      )}
                      {job.source_name && <span>via {job.source_name}</span>}
                    </p>
                  </div>
                  {job.match_score_pct != null && (
                    <Badge tone={scoreTone(job.match_score_pct)}>{Math.round(job.match_score_pct)}% match</Badge>
                  )}
                </div>

                {job.description && <p className="line-clamp-3 text-sm text-ink-300">{job.description}</p>}

                <div className="flex flex-wrap items-center gap-2">
                  <Button size="sm" onClick={() => runDraft(job, open ? draft.tone : "professional")} loading={open && draft.loading}>
                    <Sparkles size={14} /> Draft cover letter
                  </Button>
                  <Button size="sm" variant="secondary" onClick={() => saveToQueue(job)} loading={savingId === job.id}>
                    <BookmarkPlus size={14} /> Save to queue
                  </Button>
                  {job.apply_url && (
                    <a href={job.apply_url} target="_blank" rel="noreferrer">
                      <Button size="sm" variant="ghost" type="button">
                        <ExternalLink size={14} /> Open posting
                      </Button>
                    </a>
                  )}
                </div>

                {open && (
                  <div className="space-y-4 border-t border-white/10 pt-4">
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="text-xs text-ink-400">Tone:</span>
                      {TONES.map((t) => (
                        <button
                          key={t.id}
                          type="button"
                          onClick={() => runDraft(job, t.id)}
                          disabled={draft.loading}
                          className={`rounded-full border px-3 py-1 text-xs font-medium transition-colors disabled:opacity-50 ${
                            draft.tone === t.id
                              ? "border-glow-400/50 bg-glow-500/15 text-glow-200"
                              : "border-white/10 bg-white/5 text-ink-300 hover:border-glow-400/40"
                          }`}
                        >
                          {t.label}
                        </button>
                      ))}
                    </div>

                    {draft.loading && <Loader label="Writing your cover letter…" />}
                    {draft.error && <p className="text-sm text-red-300">{draft.error}</p>}

                    {draft.result && (
                      <>
                        <div className="flex items-center justify-between gap-3">
                          <Badge tone={draft.result.source === "openai" ? "forecast" : "neutral"}>
                            {draft.result.source === "openai" ? "GPT-4o" : "Smart template"}
                          </Badge>
                          <button
                            type="button"
                            onClick={copyLetter}
                            className="flex items-center gap-1.5 text-xs font-medium text-glow-300 hover:underline"
                          >
                            <Copy size={13} /> Copy
                          </button>
                        </div>
                        <pre className="whitespace-pre-wrap rounded-lg border border-white/10 bg-white/5 p-4 font-sans text-sm text-ink-200">
                          {draft.result.cover_letter}
                        </pre>
                        {draft.result.resume_bullet_suggestions?.length > 0 && (
                          <div>
                            <p className="mb-2 text-xs font-medium text-glow-300">Resume bullets to emphasize for this job</p>
                            <ul className="space-y-1.5">
                              {draft.result.resume_bullet_suggestions.map((b, i) => (
                                <li key={i} className="flex items-start gap-2 text-sm text-ink-300">
                                  <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-glow-400" /> {b}
                                </li>
                              ))}
                            </ul>
                          </div>
                        )}
                        {!isAuthenticated && (
                          <p className="text-xs text-ink-400">Log in to keep drafted applications in your queue.</p>
                        )}
                      </>
                    )}
                  </div>
                )}
              </Card>
            );
          })}

          {matchResult.board_links?.length > 0 && (
            <div className="flex flex-wrap items-center gap-2">
              <span className="text-xs text-ink-400">Search more on job boards:</span>
              {matchResult.board_links.map((l) => (
                <a
                  key={l.name}
                  href={l.url}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-1.5 rounded-full border border-glow-400/50 bg-glow-500/10 px-3 py-1 text-xs font-medium text-glow-200 transition-colors hover:bg-glow-500/20"
                >
                  {l.name} <ExternalLink size={11} />
                </a>
              ))}
            </div>
          )}
        </div>
      )}

      {/* 3. Application queue */}
      <Card>
        <p className="mb-4 flex items-center gap-1.5 font-display text-base font-semibold text-white">
          <ListChecks size={18} className="text-glow-400" /> Your application queue
        </p>

        {!isAuthenticated ? (
          <div className="flex flex-col items-start justify-between gap-3 sm:flex-row sm:items-center">
            <p className="text-sm text-ink-300">Log in to save jobs, keep your drafts, and track what you've applied to.</p>
            <Button size="sm" onClick={openLogin}>
              <SendHorizonal size={14} /> Log in
            </Button>
          </div>
        ) : queueLoading && queue.length === 0 ? (
          <Loader label="Loading your queue…" />
        ) : queueError ? (
          <p className="text-sm text-red-300">{queueError}</p>
        ) : queue.length === 0 ? (
          <p className="text-sm text-ink-300">
            Nothing here yet. Save a job or draft a cover letter and it will show up in this queue.
          </p>
        ) : (
          <ul className="divide-y divide-white/10">
            {queue.map((item) => (
              <li key={item.id} className="flex flex-wrap items-center justify-between gap-3 py-3">
                <div className="min-w-0">
                  <div className="flex flex-wrap items-center gap-2">
                    <p className="font-medium text-white">{item.job_title}</p>
                    <Badge tone={STATUS_TONE[item.status] ?? "neutral"} className="capitalize">{item.status}</Badge>
                  </div>
                  <p className="mt-1 flex flex-wrap gap-x-4 gap-y-1 text-xs text-ink-300">
                    <span className="flex items-center gap-1"><Building2 size={12} /> {item.company}</span>
                    {item.location && <span className="flex items-center gap-1"><MapPin size={12} /> {item.location}</span>}
                    {item.match_score > 0 && <span>{Math.round(item.match_score)}% match</span>}
                    <span>Saved {new Date(item.created_at).toLocaleDateString()}</span>
                  </p>
                </div>
                <div className="flex flex-wrap items-center gap-2">
                  {item.apply_url && (
                    <a href={item.apply_url} target="_blank" rel="noreferrer">
                      <Button size="sm" variant="ghost" type="button">
                        <ExternalLink size={14} /> Open
                      </Button>
                    </a>
                  )}
                  {item.status === "applied" || item.status === "skipped" ? (
                    <Button
                      size="sm"
                      variant="secondary"
                      onClick={() => updateStatus(item.id, "queued")}
                      loading={updatingId === item.id}
                    >
                      Reopen
                    </Button>
                  ) : (
                    <>
                      <Button size="sm" onClick={() => updateStatus(item.id, "applied")} loading={updatingId === item.id}>
                        Mark applied
                      </Button>
                      <Button
                        size="sm"
                        variant="secondary"
                        onClick={() => updateStatus(item.id, "skipped")}
                        disabled={updatingId === item.id}
                      >
                        Skip
                      </Button>
                    </>
                  )}
                </div>
              </li>
            ))}
          </ul>
        )}
      </Card>
    </div>
  );
}
