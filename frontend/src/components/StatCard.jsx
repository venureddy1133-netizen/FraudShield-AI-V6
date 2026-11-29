import React from "react";

const ACCENT_MAP = {
  blue: "text-blue-400 bg-blue-500/15 border-blue-500/30",
  teal: "text-emerald-400 bg-emerald-500/15 border-emerald-500/30",
  red: "text-red-400 bg-red-500/15 border-red-500/30",
  amber: "text-amber-400 bg-amber-500/15 border-amber-500/30",
};

export function StatCard({ title, value, subtitle, icon: Icon, accent = "blue" }) {
  return (
    <div className="glass-card p-5 flex flex-col justify-between gap-3">
      <div className="flex items-start justify-between gap-3">
        <p className="text-xs font-medium uppercase tracking-wider text-slate-400">{title}</p>
        {Icon && (
          <div className={`p-2 rounded-xl border ${ACCENT_MAP[accent] || ACCENT_MAP.blue}`}>
            <Icon className="w-4 h-4" />
          </div>
        )}
      </div>
      <div>
        <p className="text-2xl sm:text-3xl font-bold text-white tracking-tight">{value}</p>
        {subtitle && <p className="text-xs text-slate-400 mt-1">{subtitle}</p>}
      </div>
    </div>
  );
}
