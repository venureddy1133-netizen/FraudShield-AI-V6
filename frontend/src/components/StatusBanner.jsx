import React from "react";
import { AlertCircle, Database, Terminal, Loader2 } from "lucide-react";

export function LoadingPanel({ label = "Loading real backend metrics..." }) {
  return (
    <div className="glass-card p-12 flex flex-col items-center justify-center gap-3 text-slate-300">
      <Loader2 className="w-8 h-8 animate-spin text-blue-400" />
      <p className="text-sm">{label}</p>
    </div>
  );
}

export function ErrorPanel({ message, onRetry }) {
  return (
    <div className="glass-card p-6 border-red-500/40 bg-red-950/20 space-y-3">
      <div className="flex items-center gap-2.5 text-red-400">
        <AlertCircle className="w-5 h-5 shrink-0" />
        <h3 className="font-semibold text-sm">Backend Connection or API Error</h3>
      </div>
      <p className="text-sm text-slate-300 leading-relaxed">{message}</p>
      {onRetry && (
        <button
          onClick={onRetry}
          className="px-4 py-2 rounded-xl bg-red-600/80 hover:bg-red-500 text-white text-xs font-semibold transition-colors"
        >
          Retry Connection
        </button>
      )}
    </div>
  );
}

export function SetupRequiredPanel({ health, onRetrain, retraining }) {
  const datasetPresent = Boolean(health?.dataset_present);
  return (
    <div className="glass-card p-7 border-blue-500/30 space-y-5">
      <div className="flex items-start gap-3">
        <div className="p-2.5 rounded-xl bg-blue-500/15 border border-blue-500/30 text-blue-400">
          <Database className="w-6 h-6" />
        </div>
        <div>
          <h2 className="text-lg font-bold text-white">Model Training Required</h2>
          <p className="text-sm text-slate-300 mt-1">
            FraudShield AI V6 never displays placeholder or fabricated metrics. Train the models on the real Kaggle{" "}
            <code className="text-blue-300">creditcard.csv</code> dataset to populate analytics, SHAP explanations, and live scoring.
          </p>
        </div>
      </div>

      <div className="grid md:grid-cols-2 gap-4 text-xs">
        <div className="glass-subtle p-4 space-y-2">
          <p className="font-semibold text-slate-200 flex items-center gap-2">
            <span>1. Dataset Status:</span>
            <span className={datasetPresent ? "text-emerald-400" : "text-amber-400"}>
              {datasetPresent ? "Found at backend/data/creditcard.csv" : "Missing creditcard.csv"}
            </span>
          </p>
          <p className="text-slate-400 leading-relaxed">
            Download from <span className="text-blue-300">kaggle.com/datasets/mlg-ulb/creditcardfraud</span> and save to{" "}
            <code className="text-slate-200">backend/data/creditcard.csv</code>.
          </p>
        </div>

        <div className="glass-subtle p-4 space-y-2">
          <p className="font-semibold text-slate-200 flex items-center gap-2">
            <Terminal className="w-4 h-4 text-blue-400" />
            <span>2. Train via CLI or Button</span>
          </p>
          <pre className="bg-navy-950/90 border border-slate-800 rounded-lg p-2.5 text-blue-300 overflow-x-auto">
            cd backend && python -m app.ml.train
          </pre>
        </div>
      </div>

      {datasetPresent && (
        <button
          onClick={onRetrain}
          disabled={retraining}
          className="px-5 py-2.5 rounded-xl bg-blue-600 hover:bg-blue-500 disabled:opacity-50 text-white text-sm font-semibold transition-colors"
        >
          {retraining ? "Training Logistic Regression, Random Forest & XGBoost..." : "Run Training Pipeline Now"}
        </button>
      )}
    </div>
  );
}
