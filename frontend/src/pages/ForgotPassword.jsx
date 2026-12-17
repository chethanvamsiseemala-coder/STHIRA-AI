
import React, { useState } from "react";
import { Link } from "react-router-dom";
import {
  ShieldCheck,
  Mail,
  ArrowLeft,
  Send,
  LoaderCircle,
  CheckCircle2,
} from "lucide-react";
import { motion } from "motion/react";
import { requestPasswordReset } from "../services/authService";

export default function ForgotPassword() {
  const [email, setEmail] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");
    setSuccess(false);

    if (!email.trim()) {
      setError("Please enter your registered email address.");
      return;
    }

    try {
      setLoading(true);

      await requestPasswordReset(email);

      setSuccess(true);
    } catch (err) {
      setError(err.message || "Unable to request a password reset.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="relative flex min-h-screen items-center justify-center overflow-hidden bg-[#050A14] px-5 py-10 text-white">
      <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_top,_rgba(34,211,238,0.12),_transparent_55%)]" />

      <motion.section
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className="relative z-10 w-full max-w-md rounded-3xl border border-white/10 bg-[#101B30]/85 p-7 shadow-2xl backdrop-blur-xl sm:p-9"
      >
        <Link to="/" className="mb-8 inline-flex items-center gap-3">
          <div className="flex h-12 w-12 items-center justify-center rounded-xl border border-cyan-300/20 bg-cyan-300/10">
            <ShieldCheck size={27} className="text-cyan-300" />
          </div>

          <div>
            <h1 className="text-xl font-bold tracking-wider">
              STHIRA <span className="text-cyan-300">AI</span>
            </h1>
            <p className="text-xs text-slate-500">Know Before You Own.</p>
          </div>
        </Link>

        <div className="mb-6 flex h-14 w-14 items-center justify-center rounded-2xl border border-cyan-300/20 bg-cyan-300/10">
          <Mail size={27} className="text-cyan-300" />
        </div>

        <h2 className="text-3xl font-semibold">Forgot password?</h2>

        <p className="mt-3 text-sm leading-6 text-slate-400">
          Enter your registered email address. If eligible, Supabase will send
          you a password reset link.
        </p>

        <form onSubmit={handleSubmit} className="mt-8 space-y-5">
          <div>
            <label
              htmlFor="email"
              className="mb-2 block text-sm text-slate-300"
            >
              Email address
            </label>

            <div className="flex items-center gap-3 rounded-xl border border-white/10 bg-[#050A14]/70 px-4 focus-within:border-cyan-400/60">
              <Mail size={18} className="text-slate-500" />

              <input
                id="email"
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="you@example.com"
                autoComplete="email"
                required
                className="w-full bg-transparent py-3.5 text-sm text-white outline-none placeholder:text-slate-600"
              />
            </div>
          </div>

          {error && (
            <p
              role="alert"
              className="rounded-lg border border-red-400/20 bg-red-400/10 px-4 py-3 text-sm text-red-300"
            >
              {error}
            </p>
          )}

          {success && (
            <div
              role="status"
              className="flex gap-3 rounded-lg border border-emerald-400/20 bg-emerald-400/10 px-4 py-3 text-sm text-emerald-300"
            >
              <CheckCircle2 size={20} className="shrink-0" />
              <p>
                Your request was accepted. If the account is eligible, check
                your inbox for the password reset email.
              </p>
            </div>
          )}

          <p className="text-center text-xs leading-5 text-slate-500">
            Didn't receive the email? Check your Spam or Junk folder.
          </p>

          <button
            type="submit"
            disabled={loading}
            className="flex w-full items-center justify-center gap-2 rounded-xl bg-cyan-300 py-3.5 font-semibold text-[#050A14] transition hover:bg-cyan-200 disabled:cursor-not-allowed disabled:opacity-60"
          >
            {loading ? (
              <>
                <LoaderCircle size={18} className="animate-spin" />
                Sending request...
              </>
            ) : (
              <>
                <Send size={17} />
                Send reset link
              </>
            )}
          </button>
        </form>

        <Link
          to="/login"
          className="mt-7 flex items-center justify-center gap-2 text-sm font-medium text-slate-400 transition hover:text-cyan-300"
        >
          <ArrowLeft size={16} />
          Back to sign in
        </Link>
      </motion.section>
    </main>
  );
}
