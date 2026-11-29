import React from "react";

export function ConfusionMatrixGrid({ cm = { tn: 0, fp: 0, fn: 0, tp: 0 }, fpr = 0, fnr = 0 }) {
  return (
    <div className="grid grid-cols-2 gap-3">
      <div className="rounded-xl p-4 bg-emerald-500/10 border border-emerald-500/30">
        <p className="text-[11px] uppercase tracking-wider text-emerald-300 font-semibold">True Negative (TN)</p>
        <p className="text-2xl font-bold text-white mt-1">{cm.tn.toLocaleString()}</p>
        <p className="text-xs text-slate-400 mt-0.5">Legit predicted LOW_RISK</p>
      </div>
      <div className="rounded-xl p-4 bg-amber-500/10 border border-amber-500/30">
        <p className="text-[11px] uppercase tracking-wider text-amber-300 font-semibold">False Positive (FP)</p>
        <p className="text-2xl font-bold text-white mt-1">{cm.fp.toLocaleString()}</p>
        <p className="text-xs text-slate-400 mt-0.5">Legit flagged REVIEW (FPR: {(fpr * 100).toFixed(3)}%)</p>
      </div>
      <div className="rounded-xl p-4 bg-red-500/10 border border-red-500/30">
        <p className="text-[11px] uppercase tracking-wider text-red-300 font-semibold">False Negative (FN)</p>
        <p className="text-2xl font-bold text-white mt-1">{cm.fn.toLocaleString()}</p>
        <p className="text-xs text-slate-400 mt-0.5">Missed fraud (FNR: {(fnr * 100).toFixed(2)}%)</p>
      </div>
      <div className="rounded-xl p-4 bg-blue-500/15 border border-blue-500/40">
        <p className="text-[11px] uppercase tracking-wider text-blue-300 font-semibold">True Positive (TP)</p>
        <p className="text-2xl font-bold text-white mt-1">{cm.tp.toLocaleString()}</p>
        <p className="text-xs text-slate-400 mt-0.5">Fraud caught as REVIEW</p>
      </div>
    </div>
  );
}
