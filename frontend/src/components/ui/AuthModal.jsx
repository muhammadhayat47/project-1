import { useState } from "react";
import { Link } from "react-router-dom";
import { X, AlertCircle } from "lucide-react";
import { useAuthModal } from "../../context/AuthModalContext";
import { useAuth } from "../../context/AuthContext";
import { useToast } from "../../context/ToastContext";
import Button from "./Button";
import PasswordInput from "./PasswordInput";

export default function AuthModal() {
  const { isOpen, mode, setMode, close } = useAuthModal();
  const { login, register } = useAuth();
  const toast = useToast();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [fullName, setFullName] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleLogin(e) {
    e.preventDefault();
    setError("");
    setLoading(true);
    const res = await login(email, password);
    setLoading(false);
    if (res.ok) {
      toast.success("Welcome back!");
      close();
      setEmail("");
      setPassword("");
    } else {
      setError(res.error);
    }
  }

  async function handleRegister(e) {
    e.preventDefault();
    setError("");
    setLoading(true);
    const res = await register(fullName, email, password);
    setLoading(false);
    if (res.ok) {
      toast.success("Account created — welcome!");
      close();
      setEmail("");
      setPassword("");
      setFullName("");
    } else {
      setError(res.error);
    }
  }

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-ink-950/70 p-4 backdrop-blur-sm">
      <div className="relative w-full max-w-sm animate-rise rounded-xl2 border border-white/10 bg-ink-900 p-6 shadow-glow-lg">
        <button
          onClick={close}
          className="absolute right-4 top-4 text-ink-400 hover:text-white"
          aria-label="Close"
        >
          <X size={20} />
        </button>

        <h2 className="font-display text-xl font-semibold text-white">
          {mode === "login" ? "Welcome back" : "Create your account"}
        </h2>
        <p className="mt-1 text-sm text-ink-300">
          {mode === "login"
            ? "Log in to pick up your roadmap and applications."
            : "Free — save your resume, roadmap, and applications."}
        </p>

        <form onSubmit={mode === "login" ? handleLogin : handleRegister} className="mt-6 space-y-4">
          {mode === "register" && (
            <div>
              <label className="mb-1.5 block text-sm font-medium text-ink-200">Full name</label>
              <input
                type="text"
                required
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                className="w-full rounded-lg border border-white/15 bg-white/5 px-3 py-2.5 text-sm text-white outline-none placeholder:text-ink-400 focus:border-glow-400 focus:ring-2 focus:ring-glow-400/20"
                placeholder="Your name"
              />
            </div>
          )}

          <div>
            <label className="mb-1.5 block text-sm font-medium text-ink-200">Email</label>
            <input
              type="email"
              required
              autoComplete="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full rounded-lg border border-white/15 bg-white/5 px-3 py-2.5 text-sm text-white outline-none placeholder:text-ink-400 focus:border-glow-400 focus:ring-2 focus:ring-glow-400/20"
              placeholder="you@example.com"
            />
          </div>

          <div>
            <label className="mb-1.5 block text-sm font-medium text-ink-200">Password</label>
            <PasswordInput
              required
              autoComplete={mode === "login" ? "current-password" : "new-password"}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
            />
            {mode === "login" && (
              <div className="mt-1.5 text-right">
                <Link
                  to="/forgot-password"
                  onClick={close}
                  className="text-xs font-medium text-glow-300 hover:underline"
                >
                  Forgot password?
                </Link>
              </div>
            )}
          </div>

          {error && (
            <div className="flex gap-2 rounded-lg bg-red-500/10 p-3 text-sm text-red-300">
              <AlertCircle size={16} className="shrink-0 mt-0.5" />
              <span>{error}</span>
            </div>
          )}

          <Button type="submit" loading={loading} className="w-full">
            {mode === "login" ? "Log in" : "Create account"}
          </Button>
        </form>

        <div className="mt-6 border-t border-white/10 pt-4">
          <p className="text-center text-sm text-ink-400">
            {mode === "login" ? "Don't have an account? " : "Already have an account? "}
            <button
              onClick={() => setMode(mode === "login" ? "register" : "login")}
              className="font-medium text-glow-300 hover:underline"
            >
              {mode === "login" ? "Sign up" : "Log in"}
            </button>
          </p>
        </div>
      </div>
    </div>
  );
}
