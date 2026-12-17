
import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import {
  ArrowLeft,
  ArrowRight,
  FileText,
  ShieldCheck,
  Upload,
  Info,
  FolderPlus,
  History,
  AlertCircle,
} from "lucide-react";
import { motion } from "motion/react";

import Sidebar from "./Sidebar";
import Navbar from "./Navbar";

export default function InvestigationLayout({
  title,
  description,
  icon: Icon = FileText,
  children,
  onSubmit,
  submitLabel = "Start Analysis",
  loading = false,
  workflowOnly = false,
  notice = "Analysis depends on the availability and quality of submitted information and supporting records.",
}) {
  const navigate = useNavigate();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  return (
    <div className="min-h-screen bg-[#050A14] text-white">
      <Sidebar
        mobileOpen={mobileMenuOpen}
        onClose={() => setMobileMenuOpen(false)}
      />

      <div className="min-h-screen lg:ml-[270px]">
        <Navbar onMenuClick={() => setMobileMenuOpen(true)} />

        <main className="mx-auto max-w-[1400px] px-4 py-7 sm:px-7 lg:px-9 lg:py-9">
          <button
            type="button"
            onClick={() => navigate("/dashboard")}
            className="mb-7 inline-flex items-center gap-2 text-sm text-slate-400 transition hover:text-cyan-300"
          >
            <ArrowLeft size={17} />
            Back to Dashboard
          </button>

          <motion.section
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            className="mb-8"
          >
            <div className="flex items-start gap-4">
              <div className="flex h-14 w-14 shrink-0 items-center justify-center rounded-2xl border border-cyan-300/20 bg-cyan-300/10 text-cyan-300">
                <Icon size={27} />
              </div>

              <div>
                <p className="text-xs font-semibold tracking-[0.2em] text-cyan-400">
                  PROPERTY INTELLIGENCE
                </p>

                <h1 className="mt-2 text-2xl font-bold text-white sm:text-3xl">
                  {title}
                </h1>

                <p className="mt-2 max-w-2xl text-sm leading-6 text-slate-400">
                  {description}
                </p>
              </div>
            </div>
          </motion.section>

          <div className="grid grid-cols-1 gap-6 xl:grid-cols-[minmax(0,1.5fr)_minmax(280px,0.8fr)]">
            <section className="rounded-2xl border border-white/[0.08] bg-[#101B30]/70 p-5 backdrop-blur-xl sm:p-7">
              {workflowOnly ? (
                <div className="space-y-6">
                  <div className="flex items-center gap-2">
                    <AlertCircle size={19} className="text-amber-300" />
                    <h2 className="text-base font-semibold text-white">
                      Investigation workflow
                    </h2>
                  </div>

                  <div className="rounded-xl border border-amber-400/15 bg-amber-400/[0.05] p-4">
                    <p className="text-sm font-medium text-amber-200">
                      Dedicated module integration is not available yet.
                    </p>

                    <p className="mt-2 text-sm leading-6 text-slate-400">
                      This module does not currently submit or verify
                      information independently. You can use the existing
                      investigation workflow to upload supporting documents
                      and access the verification features currently
                      supported by the backend.
                    </p>
                  </div>

                  <div>
                    <h3 className="text-sm font-semibold text-white">
                      What you can do now
                    </h3>

                    <ol className="mt-4 space-y-4">
                      <li className="flex items-start gap-3">
                        <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-cyan-300/10 text-xs font-semibold text-cyan-200">
                          1
                        </span>
                        <p className="text-sm leading-6 text-slate-400">
                          Create a property investigation with the available
                          property details.
                        </p>
                      </li>

                      <li className="flex items-start gap-3">
                        <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-cyan-300/10 text-xs font-semibold text-cyan-200">
                          2
                        </span>
                        <p className="text-sm leading-6 text-slate-400">
                          Upload relevant property documents and wait until
                          processing is completed.
                        </p>
                      </li>

                      <li className="flex items-start gap-3">
                        <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-cyan-300/10 text-xs font-semibold text-cyan-200">
                          3
                        </span>
                        <p className="text-sm leading-6 text-slate-400">
                          Open the investigation workspace to access the
                          supported document questions and verification.
                        </p>
                      </li>
                    </ol>
                  </div>

                  <div className="flex flex-col gap-3 border-t border-white/10 pt-5 sm:flex-row">
                    <Link
                      to="/investigate"
                      className="inline-flex items-center justify-center gap-2 rounded-xl bg-cyan-300 px-5 py-3 text-sm font-semibold text-[#06111E] transition hover:bg-cyan-200"
                    >
                      <FolderPlus size={17} />
                      Create Investigation
                      <ArrowRight size={16} />
                    </Link>

                    <Link
                      to="/history"
                      className="inline-flex items-center justify-center gap-2 rounded-xl border border-white/10 bg-white/[0.04] px-5 py-3 text-sm font-semibold text-slate-200 transition hover:bg-white/[0.08]"
                    >
                      <History size={17} />
                      View Existing Investigations
                    </Link>
                  </div>
                </div>
              ) : (
                <>
                  <div className="mb-6 flex items-center gap-2">
                    <FileText size={18} className="text-cyan-300" />
                    <h2 className="text-base font-semibold text-white">
                      Investigation Details
                    </h2>
                  </div>

                  {children}

                  {onSubmit && (
                    <button
                      type="button"
                      onClick={onSubmit}
                      disabled={loading}
                      className="mt-7 inline-flex w-full items-center justify-center gap-2 rounded-xl bg-cyan-300 px-5 py-3.5 text-sm font-semibold text-[#06111E] transition hover:bg-cyan-200 disabled:cursor-not-allowed disabled:opacity-50 sm:w-auto"
                    >
                      {loading ? "Processing..." : submitLabel}
                      {!loading && <ArrowRight size={17} />}
                    </button>
                  )}
                </>
              )}
            </section>

            <aside className="space-y-5">
              <div className="rounded-2xl border border-cyan-300/10 bg-gradient-to-br from-[#10243B] to-[#0B1324] p-6">
                <ShieldCheck size={25} className="text-cyan-300" />

                <h3 className="mt-4 font-semibold text-white">
                  Evidence-first analysis
                </h3>

                <p className="mt-2 text-sm leading-6 text-slate-400">
                  STHIRA AI is designed to help organise property information
                  and examine available supporting evidence.
                </p>
              </div>

              <div className="rounded-2xl border border-amber-400/15 bg-amber-400/[0.05] p-5">
                <div className="flex items-center gap-2 text-amber-300">
                  <Info size={18} />
                  <h3 className="text-sm font-semibold">
                    Important information
                  </h3>
                </div>

                <p className="mt-3 text-xs leading-6 text-slate-400">
                  {notice} An unavailable or missing record does not establish
                  that a property is safe or legally clear. Verify important
                  matters with the relevant authorities and qualified
                  professionals.
                </p>
              </div>

              <div className="rounded-2xl border border-white/[0.08] bg-[#101B30]/60 p-5">
                <div className="flex items-center gap-2 text-slate-300">
                  <Upload size={17} />
                  <h3 className="text-sm font-medium">
                    Document preparation
                  </h3>
                </div>

                <p className="mt-2 text-xs leading-6 text-slate-500">
                  Keep relevant property documents ready. Upload supporting
                  documents after creating your investigation. STHIRA AI will
                  display processing status and information extracted from
                  submitted documents.
                </p>
              </div>
            </aside>
          </div>
        </main>
      </div>
    </div>
  );
}
