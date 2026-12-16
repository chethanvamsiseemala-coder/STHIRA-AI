
import React from "react";
import { ArrowUpRight } from "lucide-react";
import { Link } from "react-router-dom";
import { motion } from "motion/react";

export default function FeatureCard({
  title,
  description,
  icon: Icon,
  path,
  accent = "cyan",
}) {
  const accents = {
    cyan: {
      icon: "bg-cyan-300/10 text-cyan-300 border-cyan-300/15",
      hover: "group-hover:border-cyan-300/30",
      glow: "group-hover:shadow-cyan-500/5",
    },
    blue: {
      icon: "bg-blue-400/10 text-blue-300 border-blue-300/15",
      hover: "group-hover:border-blue-300/30",
      glow: "group-hover:shadow-blue-500/5",
    },
    violet: {
      icon: "bg-violet-400/10 text-violet-300 border-violet-300/15",
      hover: "group-hover:border-violet-300/30",
      glow: "group-hover:shadow-violet-500/5",
    },
  };

  const style = accents[accent] || accents.cyan;

  return (
    <motion.div
      whileHover={{ y: -4 }}
      transition={{ duration: 0.2 }}
      className="h-full"
    >
      <Link
        to={path}
        className={`group flex h-full min-h-[190px] flex-col rounded-2xl border border-white/[0.08] bg-[#101B30]/70 p-5 shadow-lg shadow-black/10 backdrop-blur-xl transition-all duration-300 hover:bg-[#132139] ${style.hover} ${style.glow}`}
      >
        <div className="flex items-start justify-between">
          <div className={`flex h-12 w-12 items-center justify-center rounded-xl border ${style.icon}`}>
            {Icon && <Icon size={23} />}
          </div>

          <ArrowUpRight
            size={19}
            className="text-slate-600 transition group-hover:-translate-y-1 group-hover:translate-x-1 group-hover:text-cyan-300"
          />
        </div>

        <div className="mt-6">
          <h3 className="text-base font-semibold text-white transition group-hover:text-cyan-200">
            {title}
          </h3>

          <p className="mt-2 text-sm leading-6 text-slate-400">
            {description}
          </p>
        </div>
      </Link>
    </motion.div>
  );
}
