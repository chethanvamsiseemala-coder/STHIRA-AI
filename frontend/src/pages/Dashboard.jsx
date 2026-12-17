
import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  Search,
  Map,
  TrendingUp,
  Scale,
  FileCheck,
  Landmark,
  Receipt,
  Wallet,
  History,
  ShieldCheck,
  ArrowRight,
  Clock3,
  Sparkles,
} from "lucide-react";
import { motion } from "motion/react";

import Sidebar from "../components/Sidebar";
import Navbar from "../components/Navbar";
import FeatureCard from "../components/FeatureCard";
import { useAuth } from "../context/AuthContext";
import { getUserProfile } from "../services/authService";

const features = [
  {
    title: "General Query",
    description: "Ask questions and explore property-related information.",
    icon: Search,
    path: "/general-query",
    accent: "cyan",
  },
  {
    title: "Land Credibility",
    description: "Investigate available land records and ownership evidence.",
    icon: Map,
    path: "/land-credibility",
    accent: "blue",
  },
  {
    title: "Land Rate Analysis",
    description: "Explore available information about property rates.",
    icon: TrendingUp,
    path: "/land-rate",
    accent: "violet",
  },
  {
    title: "Legal Status",
    description: "Review legal information and potential property concerns.",
    icon: Scale,
    path: "/legal-status",
    accent: "cyan",
  },
  {
    title: "Deed Verification",
    description: "Analyse sale deeds and agreement documents.",
    icon: FileCheck,
    path: "/deed-verification",
    accent: "blue",
  },
  {
    title: "Approvals & Permissions",
    description: "Review available approvals and permission documents.",
    icon: Landmark,
    path: "/approvals",
    accent: "violet",
  },
  {
    title: "Tax Details",
    description: "Explore property-related tax information.",
    icon: Receipt,
    path: "/tax",
    accent: "cyan",
  },
  {
    title: "Mortgage Check",
    description: "Investigate available mortgage and encumbrance evidence.",
    icon: Wallet,
    path: "/mortgage",
    accent: "blue",
  },
  {
    title: "Verification History",
    description: "View your previous investigations when available.",
    icon: History,
    path: "/history",
    accent: "violet",
  },
];

export default function Dashboard() {
  const navigate = useNavigate();
  const { user } = useAuth();

  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [profileName, setProfileName] = useState(
    user?.user_metadata?.full_name ||
    user?.email?.split("@")[0] ||
    "User"
  );

  useEffect(() => {
    let active = true;

    async function loadProfile() {
      if (!user?.id) return;

      try {
        const profile = await getUserProfile(user.id);

        if (active && profile?.full_name) {
          setProfileName(profile.full_name);
        }
      } catch (error) {
        console.warn("Profile information unavailable:", error.message);
      }
    }

    loadProfile();

    return () => {
      active = false;
    };
  }, [user?.id]);

  return (
    <div className="min-h-screen bg-[#050A14] text-white">
      <Sidebar
        mobileOpen={mobileMenuOpen}
        onClose={() => setMobileMenuOpen(false)}
      />

      <div className="min-h-screen transition-all duration-300 lg:ml-[270px]">
        <Navbar onMenuClick={() => setMobileMenuOpen(true)} />

        <main className="mx-auto max-w-[1600px] px-4 py-7 sm:px-7 lg:px-9 lg:py-9">

          {/* Welcome section */}
          <motion.section
            initial={{ opacity: 0, y: 15 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5 }}
            className="relative mb-9 overflow-hidden rounded-3xl border border-cyan-300/10 bg-gradient-to-br from-[#10243B] via-[#0B192B] to-[#10172A] p-6 sm:p-9"
          >
            <div className="pointer-events-none absolute -right-16 -top-24 h-72 w-72 rounded-full bg-cyan-400/[0.08] blur-3xl" />
            <div className="pointer-events-none absolute -bottom-28 right-1/3 h-64 w-64 rounded-full bg-blue-500/[0.08] blur-3xl" />

            <div className="relative z-10 max-w-3xl">
              <div className="mb-5 inline-flex items-center gap-2 rounded-full border border-cyan-300/15 bg-cyan-300/[0.07] px-3 py-1.5 text-xs font-medium text-cyan-300">
                <Sparkles size={14} />
                PROPERTY INTELLIGENCE PLATFORM
              </div>

              <h1 className="text-2xl font-bold tracking-tight text-white sm:text-4xl">
                Welcome back, {profileName}
              </h1>

              <p className="mt-4 max-w-2xl text-sm leading-7 text-slate-400 sm:text-base">
                Make informed property decisions with structured due diligence,
                document analysis and available verification evidence.
              </p>

              <div className="mt-7 flex flex-wrap items-center gap-4">
                <button
                  type="button"
                  onClick={() => navigate("/investigate")}
                  className="inline-flex items-center gap-2 rounded-xl bg-cyan-300 px-5 py-3 text-sm font-semibold text-[#06111E] transition hover:bg-cyan-200"
                >
                  <Search size={17} />
                  Start Investigation
                  <ArrowRight size={16} />
                </button>

                <div className="flex items-center gap-2 text-xs text-slate-400">
                  <ShieldCheck size={16} className="text-cyan-300" />
                  Know Before You Own
                </div>
              </div>
            </div>
          </motion.section>

          {/* Services heading */}
          <section>
            <div className="mb-6 flex flex-wrap items-end justify-between gap-3">
              <div>
                <p className="text-xs font-semibold tracking-[0.2em] text-cyan-400">
                  EXPLORE SERVICES
                </p>
                <h2 className="mt-2 text-xl font-bold text-white sm:text-2xl">
                  Property Intelligence
                </h2>
                <p className="mt-2 text-sm text-slate-400">
                  Choose an investigation module to get started.
                </p>
              </div>

              <span className="text-xs text-slate-500">
                {features.length} available modules
              </span>
            </div>

            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-3">
              {features.map((feature, index) => (
                <motion.div
                  key={feature.path}
                  initial={{ opacity: 0, y: 15 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: index * 0.045, duration: 0.3 }}
                >
                  <FeatureCard {...feature} />
                </motion.div>
              ))}
            </div>
          </section>

          {/* Recent investigations */}
          <section className="mt-10">
            <div className="mb-5">
              <p className="text-xs font-semibold tracking-[0.2em] text-cyan-400">
                YOUR ACTIVITY
              </p>
              <h2 className="mt-2 text-xl font-bold text-white">
                Recent Investigations
              </h2>
            </div>

            <div className="flex flex-col items-center justify-center rounded-2xl border border-dashed border-white/10 bg-[#0B1324]/60 px-5 py-12 text-center">
              <div className="flex h-14 w-14 items-center justify-center rounded-2xl border border-cyan-300/15 bg-cyan-300/[0.07]">
                <Clock3 size={25} className="text-cyan-300" />
              </div>

              <h3 className="mt-5 text-base font-semibold text-white">
                No investigations to display
              </h3>

              <p className="mt-2 max-w-md text-sm leading-6 text-slate-400">
                Your investigation history will appear here when records
                become available.
              </p>

              <button
                type="button"
                onClick={() => navigate("/investigate")}
                className="mt-5 inline-flex items-center gap-2 text-sm font-medium text-cyan-300 transition hover:text-cyan-200"
              >
                Start your first investigation
                <ArrowRight size={16} />
              </button>
            </div>
          </section>

          <footer className="mt-12 border-t border-white/[0.06] py-6 text-center text-xs text-slate-600">
            STHIRA AI · Know Before You Own
          </footer>
        </main>
      </div>
    </div>
  );
}
