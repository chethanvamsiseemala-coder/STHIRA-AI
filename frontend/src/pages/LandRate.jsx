
import React from "react";
import { Link } from "react-router-dom";
import {
  ChartNoAxesCombined,
  FileSearch,
  ArrowRight,
  History,
  Info,
} from "lucide-react";

import Sidebar from "../components/Sidebar";
import Navbar from "../components/Navbar";

export default function LandRate() {
  return (
    <div className="min-h-screen bg-[#050A14] text-white">
      <Sidebar />

      <div className="min-h-screen lg:ml-[270px]">
        <Navbar />

        <main className="mx-auto max-w-[1200px] space-y-6 px-4 py-8 sm:px-7 lg:px-9">
          <div>
            <p className="text-sm text-cyan-400">
              Property Analysis
            </p>

            <h1 className="mt-2 flex items-center gap-3 text-3xl font-semibold tracking-tight sm:text-4xl">
              <ChartNoAxesCombined className="text-cyan-300" />
              Land Rate Analysis
            </h1>

            <p className="mt-3 max-w-2xl text-sm leading-6 text-slate-400">
              Review available property valuation information through
              your investigation workspace.
            </p>
          </div>

          <section className="rounded-2xl border border-cyan-300/15 bg-gradient-to-br from-[#10223A] to-[#0B1324] p-5 sm:p-7">
            <div className="flex items-center gap-3">
              <div className="rounded-xl border border-cyan-300/20 bg-cyan-300/10 p-3 text-cyan-300">
                <FileSearch size={22} />
              </div>

              <div>
                <h2 className="text-lg font-semibold text-white">
                  Valuation is part of investigation verification
                </h2>
                <p className="mt-1 text-sm text-slate-400">
                  No separate land-rate submission is required here.
                </p>
              </div>
            </div>

            <div className="mt-5 space-y-3 text-sm leading-6 text-slate-300">
              <p>
                1. Create a property investigation or open an existing one.
              </p>
              <p>
                2. Upload the relevant property documents.
              </p>
              <p>
                3. Wait until document processing is complete.
              </p>
              <p>
                4. Run investigation verification in the workspace to view
                valuation information returned by the backend.
              </p>
            </div>

            <div className="mt-6 flex flex-wrap gap-3">
              <Link
                to="/investigate"
                className="inline-flex items-center gap-2 rounded-xl bg-cyan-300 px-5 py-3 text-sm font-semibold text-[#06111E] transition hover:bg-cyan-200"
              >
                Create Investigation
                <ArrowRight size={16} />
              </Link>

              <Link
                to="/history"
                className="inline-flex items-center gap-2 rounded-xl border border-white/10 bg-white/[0.04] px-5 py-3 text-sm font-medium text-slate-200 transition hover:bg-white/[0.08]"
              >
                <History size={16} />
                View Existing Investigations
              </Link>
            </div>
          </section>

          <div className="flex items-start gap-3 rounded-xl border border-amber-400/15 bg-amber-400/[0.04] p-4">
            <Info size={18} className="mt-0.5 shrink-0 text-amber-300" />
            <p className="text-xs leading-6 text-amber-100/80">
              Valuation figures depend on the backend's available data.
              Missing or unavailable values will not be treated as zero.
              An estimated market value is not an official guideline value
              or a guaranteed transaction price.
            </p>
          </div>
        </main>
      </div>
    </div>
  );
}
