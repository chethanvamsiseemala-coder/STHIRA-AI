
import React from "react";
import { useLocation } from "react-router-dom";
import {
  Menu,
  Bell,
  Search,
  ChevronRight,
  ShieldCheck,
} from "lucide-react";
import { useAuth } from "../context/AuthContext";

const pageTitles = {
  "/dashboard": "Dashboard",
  "/investigate": "New Investigation",
  "/general-query": "General Query",
  "/land-credibility": "Land Credibility",
  "/land-rate": "Land Rate Analysis",
  "/legal-status": "Legal Status",
  "/deed-verification": "Deed Verification",
  "/approvals": "Approvals & Permissions",
  "/tax": "Tax Details",
  "/mortgage": "Mortgage Check",
  "/history": "Verification History",
  "/profile": "Profile Settings",
};

export default function Navbar({ onMenuClick }) {
  const location = useLocation();
  const { user } = useAuth();

  const pageTitle = pageTitles[location.pathname] || "STHIRA AI";

  const fullName =
    user?.user_metadata?.full_name ||
    user?.email?.split("@")[0] ||
    "User";

  const initials = fullName
    .split(" ")
    .filter(Boolean)
    .slice(0, 2)
    .map((part) => part[0]?.toUpperCase())
    .join("");

  return (
    <header className="sticky top-0 z-30 flex h-[82px] items-center justify-between border-b border-white/[0.07] bg-[#050A14]/90 px-4 backdrop-blur-xl sm:px-7 lg:px-9">
      {/* Left section */}
      <div className="flex min-w-0 items-center gap-3">
        <button
          type="button"
          onClick={onMenuClick}
          aria-label="Open navigation"
          className="rounded-lg border border-white/10 p-2 text-slate-400 hover:text-white lg:hidden"
        >
          <Menu size={20} />
        </button>

        <div className="min-w-0">
          <div className="flex items-center gap-2 text-xs text-slate-500">
            <ShieldCheck size={13} className="text-cyan-400" />
            <span>STHIRA AI</span>
            <ChevronRight size={12} />
            <span className="truncate text-slate-300">{pageTitle}</span>
          </div>

          <h2 className="mt-1 truncate text-lg font-semibold text-white sm:text-xl">
            {pageTitle}
          </h2>
        </div>
      </div>

      {/* Right section */}
      <div className="flex items-center gap-3 sm:gap-5">
        <div className="hidden items-center gap-2 rounded-xl border border-white/10 bg-white/[0.03] px-3 py-2 text-xs text-slate-500 md:flex">
          <Search size={15} />
          <span>Property intelligence</span>
        </div>

        <button
          type="button"
          aria-label="Notifications"
          title="Notifications"
          className="relative rounded-xl border border-white/10 bg-white/[0.03] p-2.5 text-slate-400 transition hover:border-cyan-300/20 hover:text-cyan-300"
        >
          <Bell size={18} />
        </button>

        <div className="flex items-center gap-3 border-l border-white/10 pl-3 sm:pl-5">
          <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border border-cyan-300/20 bg-cyan-300/10 text-sm font-semibold text-cyan-300">
            {initials || "U"}
          </div>

          <div className="hidden max-w-[130px] sm:block">
            <p className="truncate text-sm font-medium text-white">
              {fullName}
            </p>
            <p className="text-[11px] text-slate-500">Account</p>
          </div>
        </div>
      </div>
    </header>
  );
}
