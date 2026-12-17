
import React, { useCallback, useEffect, useState } from "react";
import {
  History as HistoryIcon,
  FileSearch,
  ShieldCheck,
  ArrowRight,
  RefreshCw,
  LoaderCircle,
  AlertCircle,
  CalendarDays,
} from "lucide-react";
import { useNavigate } from "react-router-dom";
import { motion } from "motion/react";

import Sidebar from "../components/Sidebar";
import Navbar from "../components/Navbar";
import { apiRequest } from "../services/api";

function formatDate(value) {
  if (!value) return "Not available";

  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return "Not available";
  }

  return date.toLocaleString("en-IN", {
    dateStyle: "medium",
    timeStyle: "short",
  });
}

function formatLabel(value) {
  if (!value) return "Not available";

  return String(value)
    .replaceAll("_", " ")
    .replace(/\b\w/g, (letter) => letter.toUpperCase());
}

function getStatusStyle(status) {
  const normalized = String(status || "").toLowerCase();

  if (normalized === "completed") {
    return "border-emerald-400/20 bg-emerald-400/10 text-emerald-300";
  }

  if (normalized === "failed") {
    return "border-red-400/20 bg-red-400/10 text-red-300";
  }

  if (normalized === "processing" || normalized === "in_progress") {
    return "border-blue-400/20 bg-blue-400/10 text-blue-300";
  }

  return "border-amber-400/20 bg-amber-400/10 text-amber-300";
}

export default function History() {
  const navigate = useNavigate();

  const [investigations, setInvestigations] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadHistory = useCallback(async () => {
    try {
      setLoading(true);
      setError("");

      const response = await apiRequest("/investigations");

      if (!Array.isArray(response)) {
        throw new Error(
          "Unexpected response received from the investigation history service."
        );
      }

      setInvestigations(response);
    } catch (err) {
      console.error("Unable to load investigation history:", err);
      setError(
        err.message || "Unable to load your investigation history."
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadHistory();
  }, [loadHistory]);

  return (
    <div className="min-h-screen bg-[#050A14] text-white">
      <Sidebar />

      <div className="min-h-screen lg:ml-[270px]">
        <Navbar />

        <main className="mx-auto max-w-[1400px] px-4 py-8 sm:px-7 lg:px-9">
          <div className="mb-8 flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
            <div>
              <p className="text-sm text-cyan-400">
                Workspace / History
              </p>

              <h1 className="mt-3 text-3xl font-semibold tracking-tight sm:text-4xl">
                Verification History
              </h1>

              <p className="mt-3 max-w-2xl text-sm leading-6 text-slate-400">
                Review your property investigations and open
                their individual workspaces.
              </p>
            </div>

            <button
              type="button"
              onClick={loadHistory}
              disabled={loading}
              className="inline-flex items-center justify-center gap-2 self-start rounded-xl border border-white/10 bg-white/[0.04] px-4 py-2.5 text-sm text-slate-300 transition hover:bg-white/[0.08] disabled:opacity-50 sm:self-auto"
            >
              <RefreshCw
                size={16}
                className={loading ? "animate-spin" : ""}
              />
              Refresh
            </button>
          </div>

          {loading && (
            <div className="flex min-h-[280px] flex-col items-center justify-center rounded-2xl border border-white/10 bg-[#101B30]/65 p-8">
              <LoaderCircle
                size={32}
                className="animate-spin text-cyan-400"
              />
              <p className="mt-4 text-sm text-slate-400">
                Loading your investigations...
              </p>
            </div>
          )}

          {!loading && error && (
            <div className="rounded-2xl border border-red-400/20 bg-red-400/5 p-6">
              <div className="flex items-center gap-3 text-red-300">
                <AlertCircle size={21} />
                <h2 className="font-semibold">
                  Unable to load history
                </h2>
              </div>

              <p className="mt-3 text-sm leading-6 text-slate-400">
                {error}
              </p>

              <button
                type="button"
                onClick={loadHistory}
                className="mt-5 inline-flex items-center gap-2 rounded-xl bg-cyan-400 px-4 py-2.5 text-sm font-semibold text-[#050A14] hover:bg-cyan-300"
              >
                <RefreshCw size={16} />
                Try again
              </button>
            </div>
          )}

          {!loading && !error && investigations.length === 0 && (
            <motion.section
              initial={{ opacity: 0, y: 14 }}
              animate={{ opacity: 1, y: 0 }}
              className="rounded-2xl border border-white/10 bg-[#101B30]/65 p-8 text-center sm:p-12"
            >
              <div className="mx-auto grid h-16 w-16 place-items-center rounded-2xl border border-cyan-400/20 bg-cyan-400/10">
                <HistoryIcon
                  size={30}
                  className="text-cyan-400"
                />
              </div>

              <h2 className="mt-6 text-xl font-semibold">
                No investigations yet
              </h2>

              <p className="mx-auto mt-3 max-w-md text-sm leading-6 text-slate-400">
                Your property investigations will appear here
                after you create one.
              </p>

              <button
                type="button"
                onClick={() => navigate("/investigate")}
                className="mt-7 inline-flex items-center gap-2 rounded-xl bg-cyan-400 px-5 py-3 text-sm font-semibold text-[#050A14] transition hover:bg-cyan-300"
              >
                Start an Investigation
                <ArrowRight size={17} />
              </button>
            </motion.section>
          )}

          {!loading && !error && investigations.length > 0 && (
            <>
              <div className="mb-5 flex items-center gap-3">
                <div className="grid h-10 w-10 place-items-center rounded-xl border border-cyan-400/20 bg-cyan-400/10">
                  <FileSearch
                    size={20}
                    className="text-cyan-400"
                  />
                </div>

                <div>
                  <h2 className="font-semibold">
                    Your investigations
                  </h2>
                  <p className="text-xs text-slate-500">
                    {investigations.length} record
                    {investigations.length === 1 ? "" : "s"} found
                  </p>
                </div>
              </div>

              <div className="grid gap-5">
                {investigations.map((item) => {
                  const property =
                    item.submitted_inputs?.property_snapshot || {};

                  const progress = Number(item.progress);
                  const hasProgress =
                    item.progress !== null &&
                    item.progress !== undefined &&
                    Number.isFinite(progress);

                  return (
                    <motion.article
                      key={item.id}
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                      className="rounded-2xl border border-white/10 bg-[#101B30]/65 p-5 transition hover:border-cyan-400/25 sm:p-6"
                    >
                      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-start">
                        <div className="min-w-0">
                          <div className="flex flex-wrap items-center gap-3">
                            <h3 className="break-words text-lg font-semibold text-white">
                              {property.property_name || "Unnamed property"}
                            </h3>

                            <span
                              className={`rounded-full border px-3 py-1 text-xs font-medium ${getStatusStyle(item.status)}`}
                            >
                              {formatLabel(item.status)}
                            </span>
                          </div>

                          <p className="mt-2 text-sm text-slate-400">
                            {formatLabel(item.investigation_type)}
                          </p>

                          <div className="mt-4 grid gap-3 text-sm sm:grid-cols-2">
                            <div>
                              <p className="text-xs text-slate-500">
                                Property location
                              </p>
                              <p className="mt-1 text-slate-300">
                                {[property.village, property.district, property.state]
                                  .filter(Boolean)
                                  .join(", ") || "Not provided"}
                              </p>
                            </div>

                            <div>
                              <p className="text-xs text-slate-500">
                                Survey number
                              </p>
                              <p className="mt-1 text-slate-300">
                                {property.survey_number || "Not provided"}
                              </p>
                            </div>

                            <div>
                              <p className="text-xs text-slate-500">
                                Property type
                              </p>
                              <p className="mt-1 text-slate-300">
                                {formatLabel(property.property_type)}
                              </p>
                            </div>

                            <div>
                              <p className="text-xs text-slate-500">
                                Created
                              </p>
                              <p className="mt-1 flex items-center gap-2 text-slate-300">
                                <CalendarDays size={14} />
                                {formatDate(item.created_at)}
                              </p>
                            </div>
                          </div>
                        </div>

                        <button
                          type="button"
                          onClick={() =>
                            navigate(`/investigations/${item.id}`)
                          }
                          className="inline-flex shrink-0 items-center justify-center gap-2 rounded-xl bg-cyan-400 px-4 py-3 text-sm font-semibold text-[#050A14] transition hover:bg-cyan-300"
                        >
                          Open Workspace
                          <ArrowRight size={16} />
                        </button>
                      </div>

                      {hasProgress && (
                        <div className="mt-5">
                          <div className="mb-2 flex justify-between text-xs text-slate-400">
                            <span>Backend-reported progress</span>
                            <span>{progress}%</span>
                          </div>

                          <div className="h-2 overflow-hidden rounded-full bg-white/10">
                            <div
                              className="h-full rounded-full bg-cyan-400 transition-all"
                              style={{
                                width: `${Math.min(100, Math.max(0, progress))}%`,
                              }}
                            />
                          </div>
                        </div>
                      )}

                      {(item.summary || item.risk_level || item.completed_at) && (
                        <div className="mt-5 grid gap-3 border-t border-white/[0.07] pt-4 sm:grid-cols-3">
                          {item.summary && (
                            <div className="sm:col-span-3">
                              <p className="text-xs text-slate-500">
                                Summary
                              </p>
                              <p className="mt-1 text-sm leading-6 text-slate-300">
                                {item.summary}
                              </p>
                            </div>
                          )}

                          {item.risk_level && (
                            <div>
                              <p className="text-xs text-slate-500">
                                Risk level
                              </p>
                              <p className="mt-1 text-sm text-slate-300">
                                {formatLabel(item.risk_level)}
                              </p>
                            </div>
                          )}

                          {item.completed_at && (
                            <div>
                              <p className="text-xs text-slate-500">
                                Completed
                              </p>
                              <p className="mt-1 text-sm text-slate-300">
                                {formatDate(item.completed_at)}
                              </p>
                            </div>
                          )}
                        </div>
                      )}

                      <p className="mt-4 break-all border-t border-white/[0.07] pt-3 text-[11px] text-slate-600">
                        Investigation ID: {item.id}
                      </p>
                    </motion.article>
                  );
                })}
              </div>
            </>
          )}

          <div className="mt-7 rounded-2xl border border-white/10 bg-[#101B30]/50 p-5">
            <div className="flex items-center gap-3">
              <ShieldCheck className="text-cyan-400" size={21} />
              <h3 className="font-medium">
                Verification information
              </h3>
            </div>

            <p className="mt-3 text-sm leading-6 text-slate-400">
              Investigation status and extracted information are
              not, by themselves, legal confirmation of property
              ownership or title clearance. Review supporting
              evidence and official records before making decisions.
            </p>
          </div>
        </main>
      </div>
    </div>
  );
}
