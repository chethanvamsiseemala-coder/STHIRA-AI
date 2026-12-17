
import React, { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import {
  ShieldCheck,
  Mail,
  ArrowRight,
  RefreshCw,
  LoaderCircle,
} from "lucide-react";
import { motion } from "motion/react";
import {
  verifyEmailOtp,
  resendEmailOtp,
} from "../services/authService";

export default function VerifyOTP() {
  const navigate = useNavigate();

  const [email, setEmail] = useState(
    sessionStorage.getItem("sthira_pending_email") || ""
  );
  const [otp, setOtp] = useState("");
  const [loading, setLoading] = useState(false);
  const [resending, setResending] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [cooldown, setCooldown] = useState(0);

  useEffect(() => {
    if (!email) {
      navigate("/register", { replace: true });
    }
  }, [email, navigate]);

  useEffect(() => {
    if (cooldown <= 0) return;

    const timer = setTimeout(() => {
      setCooldown((value) => value - 1);
    }, 1000);

    return () => clearTimeout(timer);
  }, [cooldown]);

  async function handleVerify(event) {
    event.preventDefault();
    setError("");
    setSuccess("");

    if (!/^\d{6}$/.test(otp)) {
      setError("Please enter the complete 6-digit verification code.");
      return;
    }

    try {
      setLoading(true);

      await verifyEmailOtp(email, otp);

      sessionStorage.removeItem("sthira_pending_email");

      setSuccess("Email verified successfully. Redirecting...");

      setTimeout(() => {
        navigate("/dashboard", { replace: true });
      }, 700);
    } catch (err) {
      setError(err.message || "OTP verification failed. Please try again.");
    } finally {
      setLoading(false);
    }
  }

  async function handleResend() {
    setError("");
    setSuccess("");

    if (!email || cooldown > 0 || resending) return;

    try {
      setResending(true);

      await resendEmailOtp(email);

      setCooldown(60);
      setOtp("");
      setSuccess("A new verification code has been requested.");
    } catch (err) {
      setError(err.message || "Unable to resend the verification code.");
    } finally {
      setResending(false);
    }
  }

  if (!email) return null;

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

        <h2 className="text-3xl font-semibold">Verify your email</h2>

        <p className="mt-3 text-sm leading-6 text-slate-400">
          Enter the 6-digit verification code sent to
          <span className="mt-1 block break-all font-medium text-cyan-300">
            {email}
          </span>
        </p>

        <form onSubmit={handleVerify} className="mt-8 space-y-5">
          <div>
            <label
              htmlFor="otp"
              className="mb-3 block text-sm text-slate-300"
            >
              Verification code
            </label>

            <input
              id="otp"
              type="text"
              inputMode="numeric"
              autoComplete="one-time-code"
              maxLength={6}
              value={otp}
              onChange={(e) =>
                setOtp(e.target.value.replace(/\D/g, "").slice(0, 6))
              }
              placeholder="000000"
              className="w-full rounded-xl border border-white/10 bg-[#050A14]/70 px-4 py-4 text-center text-2xl font-semibold tracking-[0.6em] text-white outline-none placeholder:text-slate-600 focus:border-cyan-400/60"
              required
            />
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
            <p
              role="status"
              className="rounded-lg border border-emerald-400/20 bg-emerald-400/10 px-4 py-3 text-sm text-emerald-300"
            >
              {success}
            </p>
          )}

          <button
            type="submit"
            disabled={loading || otp.length !== 6}
            className="flex w-full items-center justify-center gap-2 rounded-xl bg-cyan-300 py-3.5 font-semibold text-[#050A14] transition hover:bg-cyan-200 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {loading ? (
              <>
                <LoaderCircle size={18} className="animate-spin" />
                Verifying...
              </>
            ) : (
              <>
                Verify email
                <ArrowRight size={18} />
              </>
            )}
          </button>
        </form>

        <div className="mt-7 text-center">
          <p className="text-sm text-slate-400">
            Didn't receive the code?
          </p>

          <button
            type="button"
            onClick={handleResend}
            disabled={resending || cooldown > 0}
            className="mt-3 inline-flex items-center gap-2 text-sm font-semibold text-cyan-300 transition hover:text-cyan-200 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {resending ? (
              <>
                <LoaderCircle size={16} className="animate-spin" />
                Sending...
              </>
            ) : (
              <>
                <RefreshCw size={16} />
                {cooldown > 0
                  ? `Resend available in ${cooldown}s`
                  : "Resend verification code"}
              </>
            )}
          </button>
        </div>

        <p className="mt-8 text-center text-xs text-slate-500">
          Wrong email?{" "}
          <Link
            to="/register"
            className="font-medium text-cyan-300 hover:text-cyan-200"
          >
            Register again
          </Link>
        </p>
      </motion.section>
    </main>
  );
}
