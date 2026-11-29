import React from "react";
import {
  LayoutDashboard,
  BarChart3,
  GitCompare,
  ScanSearch,
  History,
  BrainCircuit,
  ShieldCheck,
  X,
} from "lucide-react";

const NAV_ITEMS = [
  { id: "overview", label: "Overview", icon: LayoutDashboard },
  { id: "analytics", label: "Fraud Analytics", icon: BarChart3 },
  { id: "comparison", label: "Model Comparison", icon: GitCompare },
  { id: "analysis", label: "Transaction Analysis", icon: ScanSearch },
  { id: "history", label: "Transaction History", icon: History },
  { id: "insights", label: "Model Insights", icon: BrainCircuit },
];

export function Sidebar({ activeTab, onSelectTab, mobileOpen, onCloseMobile }) {
  const navContent = (
    <div className="flex flex-col h-full bg-navy-900/95 backdrop-blur-xl border-r border-slate-800/80 w-64">
      <div className="flex items-center justify-between px-5 py-5 border-b border-slate-800/80">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-xl bg-blue-500/15 border border-blue-500/30 text-blue-400">
            <ShieldCheck className="w-6 h-6" />
          </div>
          <div>
            <h1 className="text-base font-bold tracking-tight text-white">FraudShield AI</h1>
            <p className="text-[11px] font-medium text-blue-400">V6 · ML Risk Platform</p>
          </div>
        </div>
        <button
          onClick={onCloseMobile}
          className="lg:hidden p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800"
          aria-label="Close navigation"
        >
          <X className="w-5 h-5" />
        </button>
      </div>

      <nav className="flex-1 px-3 py-5 space-y-1.5 overflow-y-auto">
        {NAV_ITEMS.map((item) => {
          const Icon = item.icon;
          const active = activeTab === item.id;
          return (
            <button
              key={item.id}
              onClick={() => {
                onSelectTab(item.id);
                onCloseMobile();
              }}
              className={`w-full flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-sm font-medium transition-all ${
                active
                  ? "bg-blue-600/20 text-blue-300 border border-blue-500/40 shadow-glowBlue"
                  : "text-slate-400 hover:text-slate-100 hover:bg-slate-800/60 border border-transparent"
              }`}
            >
              <Icon className={`w-4 h-4 ${active ? "text-blue-400" : "text-slate-500"}`} />
              <span>{item.label}</span>
            </button>
          );
        })}
      </nav>

      <div className="p-4 border-t border-slate-800/80">
        <div className="glass-subtle p-3 text-xs text-slate-400 space-y-1">
          <p className="font-semibold text-slate-200">Dataset Scope</p>
          <p className="leading-relaxed">
            ULB Kaggle Credit Card Fraud (PCA V1–V28, Time, Amount). No synthetic customer identity claims.
          </p>
        </div>
      </div>
    </div>
  );

  return (
    <>
      <aside className="hidden lg:block shrink-0">{navContent}</aside>
      {mobileOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex">
          <div className="fixed inset-0 bg-black/60 backdrop-blur-sm" onClick={onCloseMobile} />
          <div className="relative z-10">{navContent}</div>
        </div>
      )}
    </>
  );
}
