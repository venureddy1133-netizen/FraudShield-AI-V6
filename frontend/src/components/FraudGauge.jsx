import React from "react";

export function FraudGauge({ probability = 0, threshold = 0.5, decision = "LOW_RISK" }) {
  const clamped = Math.max(0, Math.min(1, Number(probability) || 0));
  const clampedThresh = Math.max(0.01, Math.min(0.99, Number(threshold) || 0.5));
  const pct = (clamped * 100).toFixed(2);

  const radius = 80;
  const circumference = Math.PI * radius;
  const strokeOffset = circumference * (1 - clamped);

  const threshAngle = Math.PI * (1 - clampedThresh);
  const tx = 100 + radius * Math.cos(threshAngle);
  const ty = 100 - radius * Math.sin(threshAngle);

  const isReview = decision === "REVIEW";
  const strokeColor = isReview ? "#ef4444" : "#10b981";

  return (
    <div className="flex flex-col items-center">
      <svg viewBox="0 0 200 120" className="w-60 h-36">
        <path d="M 20 100 A 80 80 0 0 1 180 100" fill="none" stroke="#1e293b" strokeWidth="16" strokeLinecap="round" />
        <path
          d="M 20 100 A 80 80 0 0 1 180 100"
          fill="none"
          stroke={strokeColor}
          strokeWidth="16"
          strokeLinecap="round"
          strokeDasharray={circumference}
          strokeDashoffset={strokeOffset}
          style={{ transition: "stroke-dashoffset 0.6s ease, stroke 0.3s ease" }}
        />
        <circle cx={tx} cy={ty} r="5" fill="#38bdf8" stroke="#050a18" strokeWidth="2" />
        <text x="100" y="82" textAnchor="middle" fill="#ffffff" fontSize="24" fontWeight="700">{pct}%</text>
        <text x="100" y="102" textAnchor="middle" fill="#94a3b8" fontSize="10">Fraud Probability</text>
        <text x="20" y="116" textAnchor="middle" fill="#64748b" fontSize="9">0%</text>
        <text x="180" y="116" textAnchor="middle" fill="#64748b" fontSize="9">100%</text>
      </svg>

      <div className="flex items-center gap-3 mt-1">
        <span
          className={`px-3.5 py-1 rounded-full text-xs font-bold tracking-wide border ${
            isReview
              ? "bg-red-500/15 text-red-300 border-red-500/40 shadow-glowRed"
              : "bg-emerald-500/15 text-emerald-300 border-emerald-500/40 shadow-glowTeal"
          }`}
        >
          {decision}
        </span>
        <span className="text-xs text-slate-400">
          Threshold: <strong className="text-sky-400">{(clampedThresh * 100).toFixed(0)}%</strong>
        </span>
      </div>
    </div>
  );
}
