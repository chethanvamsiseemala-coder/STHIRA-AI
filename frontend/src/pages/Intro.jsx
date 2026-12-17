
import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  Building2,
  Home,
  MapPin,
  Landmark,
  ShieldCheck,
  ArrowRight,
  SkipForward,
} from "lucide-react";
import { motion, useReducedMotion } from "motion/react";

const propertyIcons = [
  { Icon: Home, x: "-35vw", y: "-25vh" },
  { Icon: Building2, x: "35vw", y: "-25vh" },
  { Icon: MapPin, x: "-35vw", y: "25vh" },
  { Icon: Landmark, x: "35vw", y: "25vh" },
];

export default function Intro() {
  const navigate = useNavigate();
  const reduceMotion = useReducedMotion();
  const [finished, setFinished] = useState(false);

  useEffect(() => {
    if (reduceMotion) {
      setFinished(true);
      return;
    }

    const timer = setTimeout(() => {
      setFinished(true);
    }, 2600);

    return () => clearTimeout(timer);
  }, [reduceMotion]);

  function continueToLogin() {
    navigate("/login", { replace: true });
  }

  return (
    <main className="relative min-h-screen overflow-hidden bg-[#050A14] text-white flex items-center justify-center px-6">
      {/* Background lighting */}
      <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_center,_rgba(34,211,238,0.13),_transparent_60%)]" />

      <div className="absolute w-80 h-80 rounded-full bg-blue-600/10 blur-[110px]" />

      {/* Animated property icons */}
      {!reduceMotion &&
        propertyIcons.map(({ Icon, x, y }, index) => (
          <motion.div
            key={index}
            initial={{ x, y, opacity: 0, scale: 0.5 }}
            animate={{
              x: 0,
              y: 0,
              opacity: finished ? 0 : 0.8,
              scale: 1,
            }}
            transition={{ duration: 1.5, delay: index * 0.1 }}
            className="absolute z-10 rounded-2xl border border-cyan-300/20 bg-[#101B30]/70 p-5 text-cyan-300 shadow-lg shadow-cyan-500/10"
          >
            <Icon size={30} />
          </motion.div>
        ))}

      {/* Main branding */}
      <motion.section
        initial={reduceMotion ? false : { opacity: 0, scale: 0.85 }}
        animate={{ opacity: finished ? 1 : 0, scale: finished ? 1 : 0.85 }}
        transition={{ duration: 0.8 }}
        className="relative z-20 text-center max-w-xl"
      >
        <div className="mx-auto mb-7 flex h-20 w-20 items-center justify-center rounded-3xl border border-cyan-300/30 bg-cyan-300/10 shadow-xl shadow-cyan-500/20">
          <ShieldCheck size={42} className="text-cyan-300" />
        </div>

        <h1 className="text-5xl sm:text-7xl font-bold tracking-[0.12em]">
          STHIRA
          <span className="text-cyan-300"> AI</span>
        </h1>

        <p className="mt-5 text-lg sm:text-xl tracking-wide text-slate-300">
          Know Before You Own.
        </p>

        <p className="mt-3 text-sm text-slate-500">
          AI-powered property due diligence for India
        </p>

        <button
          onClick={continueToLogin}
          className="mt-10 inline-flex items-center gap-3 rounded-xl bg-cyan-300 px-7 py-3.5 font-semibold text-[#050A14] transition hover:bg-cyan-200 hover:shadow-lg hover:shadow-cyan-400/20"
        >
          Get Started
          <ArrowRight size={18} />
        </button>
      </motion.section>

      {/* Skip animation */}
      {!finished && !reduceMotion && (
        <button
          onClick={() => setFinished(true)}
          className="absolute bottom-8 right-8 z-30 flex items-center gap-2 rounded-lg border border-white/10 bg-white/5 px-4 py-2 text-sm text-slate-400 transition hover:text-white"
        >
          Skip
          <SkipForward size={15} />
        </button>
      )}

      <p className="absolute bottom-7 left-6 text-xs text-slate-600">
        STHIRA AI · PROPERTY INTELLIGENCE
      </p>
    </main>
  );
}
