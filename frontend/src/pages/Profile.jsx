import React, { useEffect, useState } from "react";
import {
  UserRound,
  Mail,
  Phone,
  Languages,
  ShieldCheck,
  AlertCircle,
} from "lucide-react";

import Sidebar from "../components/Sidebar";
import Navbar from "../components/Navbar";
import { useAuth } from "../context/AuthContext";
import { getUserProfile } from "../services/authService";

export default function Profile() {
  const { user } = useAuth();

  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;

    async function loadProfile() {
      if (!user?.id) {
        setLoading(false);
        return;
      }

      try {
        const data = await getUserProfile(user.id);

        if (active) {
          setProfile(data);
          setError("");
        }
      } catch (err) {
        if (active) {
          setError(
            err.message || "Unable to load profile information."
          );
        }
      } finally {
        if (active) setLoading(false);
      }
    }

    loadProfile();

    return () => {
      active = false;
    };
  }, [user?.id]);

  const displayName =
    profile?.full_name ||
    user?.user_metadata?.full_name ||
    "User";

  const fields = [
    {
      label: "Full Name",
      value: displayName,
      icon: UserRound,
    },
    {
      label: "Email Address",
      value: user?.email || "Not available",
      icon: Mail,
    },
    {
      label: "Phone Number",
      value: profile?.phone || "Not provided",
      icon: Phone,
    },
    {
      label: "Preferred Language",
      value: profile?.preferred_language || "Not specified",
      icon: Languages,
    },
  ];

  return (
    <div className="min-h-screen bg-[#050A14] text-white">
      <Sidebar />

      <div className="min-h-screen lg:ml-[270px]">
        <Navbar />

        <main className="mx-auto max-w-[1200px] px-4 py-8 sm:px-7 lg:px-9">
          <div className="mb-8">
            <p className="text-sm text-cyan-400">
              Workspace / Profile
            </p>

            <h1 className="mt-3 text-3xl font-semibold tracking-tight sm:text-4xl">
              Profile Settings
            </h1>

            <p className="mt-3 text-sm text-slate-400">
              View your account information and profile details.
            </p>
          </div>

          <section className="rounded-2xl border border-white/10 bg-[#101B30]/65 p-6 sm:p-8">
            <div className="flex flex-col items-start gap-5 border-b border-white/10 pb-7 sm:flex-row sm:items-center">
              <div className="grid h-16 w-16 place-items-center rounded-2xl border border-cyan-400/20 bg-cyan-400/10">
                <UserRound size={30} className="text-cyan-400" />
              </div>

              <div>
                <h2 className="text-xl font-semibold">
                  {displayName}
                </h2>

                <p className="mt-1 text-sm text-slate-400">
                  {user?.email || "Account email unavailable"}
                </p>

                <div className="mt-3 inline-flex items-center gap-2 rounded-full border border-emerald-400/20 bg-emerald-400/5 px-3 py-1 text-xs text-emerald-400">
                  <ShieldCheck size={14} />
                  Authenticated account
                </div>
              </div>
            </div>

            {loading ? (
              <p className="py-10 text-center text-sm text-slate-400">
                Loading profile information...
              </p>
            ) : error ? (
              <div className="mt-6 flex gap-3 rounded-xl border border-amber-400/20 bg-amber-400/5 p-4">
                <AlertCircle
                  size={19}
                  className="shrink-0 text-amber-400"
                />
                <p className="text-sm leading-6 text-slate-300">
                  {error}
                </p>
              </div>
            ) : (
              <div className="mt-7 grid gap-5 sm:grid-cols-2">
                {fields.map((field) => {
                  const Icon = field.icon;

                  return (
                    <div
                      key={field.label}
                      className="rounded-xl border border-white/10 bg-[#0B1324] p-5"
                    >
                      <div className="flex items-center gap-3">
                        <Icon
                          size={19}
                          className="text-cyan-400"
                        />
                        <p className="text-sm text-slate-400">
                          {field.label}
                        </p>
                      </div>

                      <p className="mt-4 break-words text-base font-medium text-white">
                        {field.value}
                      </p>
                    </div>
                  );
                })}
              </div>
            )}

            <p className="mt-7 border-t border-white/10 pt-5 text-xs leading-6 text-slate-500">
              Profile editing and account preference updates will
              be connected after the corresponding backend and
              database update flow is confirmed.
            </p>
          </section>
        </main>
      </div>
    </div>
  );
}