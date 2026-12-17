import React from "react";
import {
  History as HistoryIcon,
  FileSearch,
  ShieldCheck,
  ArrowRight,
} from "lucide-react";
import { Link } from "react-router-dom";
import { motion } from "motion/react";

import Sidebar from "../components/Sidebar";
import Navbar from "../components/Navbar";

export default function History() {
  return (
    <div className="min-h-screen bg-[#050A14] text-white">
      <Sidebar />

      <div className="min-h-screen lg:ml-[270px]">
        <Navbar />

        <main className="mx-auto max-w-[1400px] px-4 py-8 sm:px-7 lg:px-9">
          <div className="mb-8">
            <p className="text-sm text-cyan-400">
              Workspace / History
            </p>

            <h1 className="mt-3 text-3xl font-semibold tracking-tight sm:text-4xl">
              Verification History
            </h1>

            <p className="mt-3 max-w-2xl text-sm leading-6 text-slate-400">
              Review your previous property investigations and
              their available reports.
            </p>
          </div>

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
              No investigation history available
            </h2>

            <p className="mx-auto mt-3 max-w-md text-sm leading-6 text-slate-400">
              Your completed investigations will appear here
              when the history service is connected and records
              are available.
            </p>

            <Link
              to="/investigate"
              className="mt-7 inline-flex items-center gap-2 rounded-xl bg-cyan-400 px-5 py-3 text-sm font-semibold text-[#050A14] transition hover:bg-cyan-300"
            >
              Start an Investigation
              <ArrowRight size={17} />
            </Link>
          </motion.section>

          <div className="mt-6 grid gap-5 md:grid-cols-2">
            <div className="rounded-2xl border border-white/10 bg-[#101B30]/50 p-5">
              <div className="flex items-center gap-3">
                <FileSearch className="text-cyan-400" size={21} />
                <h3 className="font-medium">
                  Investigation records
                </h3>
              </div>

              <p className="mt-3 text-sm leading-6 text-slate-400">
                Records will be displayed once the backend
                history API is available.
              </p>
            </div>

            <div className="rounded-2xl border border-white/10 bg-[#101B30]/50 p-5">
              <div className="flex items-center gap-3">
                <ShieldCheck className="text-cyan-400" size={21} />
                <h3 className="font-medium">
                  Evidence and reports
                </h3>
              </div>

              <p className="mt-3 text-sm leading-6 text-slate-400">
                Available evidence, verification status and
                generated reports will be shown with their
                relevant timestamps.
              </p>
            </div>
          </div>
        </main>
      </div>
    </div>
  );
}