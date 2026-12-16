
import React, { useState } from "react";
import { NavLink, useNavigate } from "react-router-dom";
import {
  ShieldCheck,
  LayoutDashboard,
  Search,
  Map,
  TrendingUp,
  Scale,
  FileCheck,
  Landmark,
  Receipt,
  Wallet,
  History,
  UserRound,
  ChevronLeft,
  ChevronRight,
  LogOut,
  X,
} from "lucide-react";
import { logoutUser } from "../services/authService";

const navigation = [
  {
    title: "OVERVIEW",
    items: [
      { name: "Dashboard", path: "/dashboard", icon: LayoutDashboard },
      { name: "General Query", path: "/general-query", icon: Search },
    ],
  },
  {
    title: "PROPERTY INTELLIGENCE",
    items: [
      { name: "Land Credibility", path: "/land-credibility", icon: Map },
      { name: "Land Rate Analysis", path: "/land-rate", icon: TrendingUp },
      { name: "Legal Status", path: "/legal-status", icon: Scale },
      { name: "Deed Verification", path: "/deed-verification", icon: FileCheck },
      { name: "Approvals & Permissions", path: "/approvals", icon: Landmark },
      { name: "Tax Details", path: "/tax", icon: Receipt },
      { name: "Mortgage Check", path: "/mortgage", icon: Wallet },
    ],
  },
  {
    title: "YOUR ACCOUNT",
    items: [
      { name: "Verification History", path: "/history", icon: History },
      { name: "Profile Settings", path: "/profile", icon: UserRound },
    ],
  },
];

export default function Sidebar({ mobileOpen = false, onClose }) {
  const [collapsed, setCollapsed] = useState(false);
  const [loggingOut, setLoggingOut] = useState(false);
  const navigate = useNavigate();

  async function handleLogout() {
    try {
      setLoggingOut(true);
      await logoutUser();
      navigate("/login", { replace: true });
    } catch (error) {
      console.error("Logout failed:", error);
      alert(error.message || "Unable to sign out. Please try again.");
    } finally {
      setLoggingOut(false);
    }
  }

  return (
    <>
      {mobileOpen && (
        <button
          type="button"
          aria-label="Close navigation"
          onClick={onClose}
          className="fixed inset-0 z-40 bg-black/60 backdrop-blur-sm lg:hidden"
        />
      )}

      <aside
        className={`fixed left-0 top-0 z-50 flex h-screen flex-col border-r border-white/[0.07] bg-[#091323] transition-all duration-300
        ${collapsed ? "w-[82px]" : "w-[270px]"}
        ${mobileOpen ? "translate-x-0" : "-translate-x-full lg:translate-x-0"}
        `}
      >
        {/* Brand */}
        <div className="flex h-[82px] shrink-0 items-center justify-between border-b border-white/[0.07] px-5">
          <div className="flex items-center gap-3 overflow-hidden">
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl border border-cyan-300/20 bg-cyan-300/10">
              <ShieldCheck size={23} className="text-cyan-300" />
            </div>

            {!collapsed && (
              <div className="whitespace-nowrap">
                <h1 className="text-lg font-bold tracking-wider text-white">
                  STHIRA <span className="text-cyan-300">AI</span>
                </h1>
                <p className="text-[10px] tracking-widest text-slate-500">
                  KNOW BEFORE YOU OWN
                </p>
              </div>
            )}
          </div>

          <button
            type="button"
            onClick={onClose}
            className="text-slate-400 hover:text-white lg:hidden"
            aria-label="Close sidebar"
          >
            <X size={19} />
          </button>
        </div>

        {/* Navigation */}
        <nav className="flex-1 space-y-7 overflow-y-auto px-3 py-6">
          {navigation.map((group) => (
            <div key={group.title}>
              {!collapsed && (
                <p className="mb-3 px-3 text-[10px] font-semibold tracking-[0.18em] text-slate-500">
                  {group.title}
                </p>
              )}

              <div className="space-y-1">
                {group.items.map(({ name, path, icon: Icon }) => (
                  <NavLink
                    key={path}
                    to={path}
                    end={path === "/dashboard"}
                    onClick={onClose}
                    title={collapsed ? name : undefined}
                    className={({ isActive }) =>
                      `group flex items-center gap-3 rounded-xl px-3 py-3 text-[13px] transition-all duration-200 ${
                        isActive
                          ? "border border-cyan-300/15 bg-cyan-300/10 font-semibold text-cyan-300"
                          : "text-slate-400 hover:bg-white/[0.04] hover:text-white"
                      }`
                    }
                  >
                    <Icon size={18} className="shrink-0" />
                    {!collapsed && (
                      <span className="truncate">{name}</span>
                    )}
                  </NavLink>
                ))}
              </div>
            </div>
          ))}
        </nav>

        {/* Bottom actions */}
        <div className="shrink-0 space-y-2 border-t border-white/[0.07] p-3">
          <button
            type="button"
            onClick={handleLogout}
            disabled={loggingOut}
            className="flex w-full items-center gap-3 rounded-xl px-3 py-3 text-sm text-slate-400 transition hover:bg-red-400/10 hover:text-red-300 disabled:opacity-50"
          >
            <LogOut size={18} />
            {!collapsed && (
              <span>{loggingOut ? "Signing out..." : "Sign out"}</span>
            )}
          </button>

          <button
            type="button"
            onClick={() => setCollapsed(!collapsed)}
            className="hidden w-full items-center justify-center rounded-xl border border-white/[0.07] py-2 text-slate-500 transition hover:bg-white/[0.04] hover:text-white lg:flex"
            aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"}
          >
            {collapsed ? <ChevronRight size={17} /> : <ChevronLeft size={17} />}
          </button>
        </div>
      </aside>
    </>
  );
}
