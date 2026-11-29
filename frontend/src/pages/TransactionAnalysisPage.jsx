import React, { useEffect, useState } from "react";
import {
  Play,
  RotateCcw,
  Upload,
  Info,
  AlertTriangle,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Loader2,
} from "lucide-react";
import { api } from "../services/api";
import { FraudGauge } from "../components/FraudGauge";
import { ShapContributionChart } from "../charts/ShapContributionChart";

const PCA_KEYS = Array.from({ length: 28 }, (_, i) => `V${i + 1}`);
const EMPTY_FEATURES = {
  Time: 0,
  Amount: 0,
  ...Object.fromEntries(PCA_KEYS.map((k) => [k, 0])),
};

export function TransactionAnalysisPage({
  overviewData,
  modelsData,
  selectedModel,
  onShowToast,
  onPredictionCreated,
}) {
  const [features, setFeatures] = useState(EMPTY_FEATURES);
  const [threshold, setThreshold] = useState(0.5);
  const [showAllPca, setShowAllPca] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [result, setResult] = useState(null);
  const [loadedSampleLabel, setLoadedSampleLabel] = useState("");

  const [batchFile, setBatchFile] = useState(null);
  const [batchLoading, setBatchLoading] = useState(false);
  const [batchResult, setBatchResult] = useState(null);

  const holdoutSamples = overviewData?.holdout_samples || { legitimate: [], fraudulent: [] };

  useEffect(() => {
    const modelMeta = (modelsData?.models || []).find((m) => m.model_id === selectedModel);
    if (modelMeta?.recommended_threshold) {
      setThreshold(Number(modelMeta.recommended_threshold));
    }
  }, [modelsData, selectedModel]);

  const handleFeatureChange = (key, rawVal) => {
    setFeatures((prev) => ({
      ...prev,
      [key]: rawVal === "" ? "" : Number(rawVal),
    }));
  };

  const loadHoldoutSample = (type) => {
    const list = holdoutSamples[type] || [];
    if (list.length === 0) {
      onShowToast("error", `No real ${type} holdout samples available.`);
      return;
    }
    const chosen = list[Math.floor(Math.random() * list.length)];
    setFeatures({ ...chosen.features });
    setLoadedSampleLabel(chosen.sample_label);
    onShowToast("success", `Loaded real dataset sample: ${chosen.sample_label}`);
  };

  const handleReset = () => {
    setFeatures(EMPTY_FEATURES);
    setLoadedSampleLabel("");
    setResult(null);
  };

  const handleAnalyze = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      const numericFeatures = {};
      for (const key of ["Time", ...PCA_KEYS, "Amount"]) {
        const val = Number(features[key]);
        if (!Number.isFinite(val)) {
          throw new Error(`Invalid numeric value for feature ${key}.`);
        }
        numericFeatures[key] = val;
      }

      const res = await api.predictSingle({
        features: numericFeatures,
        model_id: selectedModel || null,
        threshold,
      });
      setResult(res);
      onShowToast(
        res.decision === "REVIEW" ? "error" : "success",
        `Scored ${res.decision} (${(res.fraud_probability * 100).toFixed(2)}% probability)`
      );
      if (onPredictionCreated) onPredictionCreated();
    } catch (err) {
      onShowToast("error", err.message || "Prediction failed.");
    } finally {
      setSubmitting(false);
    }
  };

  const handleBatchSubmit = async (e) => {
    e.preventDefault();
    if (!batchFile) {
      onShowToast("error", "Please select a .csv file first.");
      return;
    }
    setBatchLoading(true);
    try {
      const res = await api.predictBatch({
        file: batchFile,
        model_id: selectedModel || null,
        threshold,
      });
      setBatchResult(res);
      onShowToast("success", `Batch complete: ${res.valid_rows_scored} rows scored (${res.review_count} flagged REVIEW).`);
      if (onPredictionCreated) onPredictionCreated();
    } catch (err) {
      onShowToast("error", err.message || "Batch scoring failed.");
    } finally {
      setBatchLoading(false);
    }
  };

  const visiblePca = showAllPca ? PCA_KEYS : PCA_KEYS.slice(0, 12);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-white">Transaction Analysis & SHAP Attribution</h2>
          <p className="text-sm text-slate-400 mt-1">
            Score dataset-compatible PCA transactions (<code className="text-blue-300">Time, V1–V28, Amount</code>) and inspect genuine SHAP contributions.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            onClick={() => loadHoldoutSample("legitimate")}
            disabled={!holdoutSamples.legitimate?.length}
            className="px-3.5 py-2 rounded-xl text-xs font-semibold bg-emerald-500/15 hover:bg-emerald-500/25 border border-emerald-500/35 text-emerald-300 disabled:opacity-40 transition-colors"
          >
            Load Real Legit Holdout Sample
          </button>
          <button
            type="button"
            onClick={() => loadHoldoutSample("fraudulent")}
            disabled={!holdoutSamples.fraudulent?.length}
            className="px-3.5 py-2 rounded-xl text-xs font-semibold bg-red-500/15 hover:bg-red-500/25 border border-red-500/35 text-red-300 disabled:opacity-40 transition-colors"
          >
            Load Real Fraud Holdout Sample
          </button>
          <button
            type="button"
            onClick={handleReset}
            className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl text-xs font-semibold bg-slate-800 hover:bg-slate-700 text-slate-300 transition-colors"
          >
            <RotateCcw className="w-3.5 h-3.5" />
            <span>Reset</span>
          </button>
        </div>
      </div>

      {loadedSampleLabel && (
        <div className="glass-subtle px-4 py-2.5 text-xs text-blue-300 flex items-center gap-2 border-blue-500/30">
          <Info className="w-4 h-4 shrink-0" />
          <span>Active form pre-filled from unseen chronological holdout record: <strong>{loadedSampleLabel}</strong></span>
        </div>
      )}

      <div className="grid grid-cols-1 xl:grid-cols-12 gap-6">
        <form onSubmit={handleAnalyze} className="glass-card p-6 xl:col-span-7 space-y-5">
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1.5">Amount ($)</label>
              <input
                type="number"
                step="any"
                min="0"
                required
                value={features.Amount}
                onChange={(e) => handleFeatureChange("Amount", e.target.value)}
                className="w-full rounded-xl bg-navy-950/90 border border-slate-700 px-3 py-2 text-sm text-white focus:border-blue-500 focus:outline-none"
              />
            </div>

            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1.5">Time (seconds)</label>
              <input
                type="number"
                step="any"
                min="0"
                required
                value={features.Time}
                onChange={(e) => handleFeatureChange("Time", e.target.value)}
                className="w-full rounded-xl bg-navy-950/90 border border-slate-700 px-3 py-2 text-sm text-white focus:border-blue-500 focus:outline-none"
              />
            </div>

            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1.5">
                Decision Threshold: <span className="text-sky-400 font-bold">{(threshold * 100).toFixed(0)}%</span>
              </label>
              <input
                type="range"
                min="0.05"
                max="0.95"
                step="0.01"
                value={threshold}
                onChange={(e) => setThreshold(Number(e.target.value))}
                className="w-full accent-blue-500 mt-2 cursor-pointer"
              />
            </div>
          </div>

          <div className="space-y-3">
            <div className="flex items-center justify-between">
              <p className="text-xs font-semibold uppercase tracking-wider text-slate-400">
                Anonymized PCA Components (V1–V28)
              </p>
              <button
                type="button"
                onClick={() => setShowAllPca((prev) => !prev)}
                className="inline-flex items-center gap-1 text-xs text-blue-400 hover:text-blue-300 font-medium"
              >
                {showAllPca ? (
                  <>
                    <span>Collapse V13–V28</span>
                    <ChevronUp className="w-3.5 h-3.5" />
                  </>
                ) : (
                  <>
                    <span>Show All 28 PCA Features</span>
                    <ChevronDown className="w-3.5 h-3.5" />
                  </>
                )}
              </button>
            </div>

            <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5">
              {visiblePca.map((key) => (
                <div key={key}>
                  <label className="block text-[11px] font-medium text-slate-400 mb-1">{key}</label>
                  <input
                    type="number"
                    step="any"
                    required
                    value={features[key]}
                    onChange={(e) => handleFeatureChange(key, e.target.value)}
                    className="w-full rounded-lg bg-navy-950/80 border border-slate-800 px-2.5 py-1.5 text-xs text-slate-100 focus:border-blue-500 focus:outline-none"
                  />
                </div>
              ))}
            </div>
          </div>

          <button
            type="submit"
            disabled={submitting}
            className="w-full inline-flex items-center justify-center gap-2 py-3 rounded-xl bg-blue-600 hover:bg-blue-500 disabled:opacity-50 text-white text-sm font-bold transition-colors shadow-glowBlue"
          >
            {submitting ? <Loader2 className="w-4 h-4 animate-spin" /> : <Play className="w-4 h-4" />}
            <span>{submitting ? "Scoring & Computing SHAP..." : "Analyze Transaction"}</span>
          </button>
        </form>

        <div className="glass-card p-6 xl:col-span-5 flex flex-col justify-between space-y-5">
          {!result ? (
            <div className="flex-1 flex flex-col items-center justify-center text-center py-12 space-y-3">
              <div className="p-3 rounded-2xl bg-slate-800/70 text-slate-400">
                <Info className="w-7 h-7" />
              </div>
              <p className="text-sm font-semibold text-slate-200">Ready to Score</p>
              <p className="text-xs text-slate-400 max-w-xs leading-relaxed">
                Load a real unseen holdout transaction or enter feature values, then click{" "}
                <strong>Analyze Transaction</strong> to generate a real probability and SHAP attribution.
              </p>
            </div>
          ) : (
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <h3 className="text-base font-semibold text-white">Prediction Result</h3>
                <span className="text-xs text-slate-400 font-mono">ID: {result.transaction_id.slice(0, 8)}…</span>
              </div>

              <FraudGauge
                probability={result.fraud_probability}
                threshold={result.threshold}
                decision={result.decision}
              />

              <div className="grid grid-cols-2 gap-2.5 text-xs">
                <div className="glass-subtle p-3">
                  <p className="text-slate-400">Model Used</p>
                  <p className="font-semibold text-white mt-0.5">{result.model_display_name}</p>
                </div>
                <div className="glass-subtle p-3">
                  <p className="text-slate-400">SHAP Base Value</p>
                  <p className="font-semibold text-sky-300 mt-0.5">{result.base_value.toFixed(4)}</p>
                </div>
              </div>

              <div className="glass-subtle p-3.5 text-xs text-slate-300 space-y-1.5 border-amber-500/25">
                <p className="font-semibold text-amber-300 flex items-center gap-1.5">
                  <AlertTriangle className="w-3.5 h-3.5" />
                  <span>Model Attribution vs. Causation</span>
                </p>
                <p className="text-slate-400 leading-relaxed">{result.attribution_disclaimer}</p>
              </div>
            </div>
          )}
        </div>
      </div>

      {result && (
        <div className="glass-card p-6 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h3 className="text-base font-semibold text-white">Top SHAP Feature Contributions</h3>
              <p className="text-xs text-slate-400">
                Red bars push predicted fraud risk higher; green bars push predicted fraud risk lower.
              </p>
            </div>
            <div className="flex items-center gap-4 text-xs">
              <span className="inline-flex items-center gap-1.5 text-red-400">
                <span className="w-2.5 h-2.5 rounded-sm bg-red-500" /> Increases Risk
              </span>
              <span className="inline-flex items-center gap-1.5 text-emerald-400">
                <span className="w-2.5 h-2.5 rounded-sm bg-emerald-500" /> Decreases Risk
              </span>
            </div>
          </div>
          <ShapContributionChart contributions={result.top_shap_contributions} mode="local" />
        </div>
      )}

      <div className="glass-card p-6 space-y-4">
        <div>
          <h3 className="text-base font-semibold text-white flex items-center gap-2">
            <Upload className="w-4 h-4 text-blue-400" />
            <span>CSV Batch Transaction Scoring</span>
          </h3>
          <p className="text-xs text-slate-400 mt-1">
            Upload a CSV containing <code className="text-blue-300">Time, V1–V28, Amount</code> columns (up to 1,000 rows per upload). All valid rows are scored with SHAP and stored in SQLite.
          </p>
        </div>

        <form onSubmit={handleBatchSubmit} className="flex flex-wrap items-center gap-3">
          <input
            type="file"
            accept=".csv"
            onChange={(e) => setBatchFile(e.target.files?.[0] || null)}
            className="text-xs text-slate-300 file:mr-3 file:py-2 file:px-4 file:rounded-xl file:border-0 file:text-xs file:font-semibold file:bg-slate-800 file:text-blue-300 hover:file:bg-slate-700 cursor-pointer"
          />
          <button
            type="submit"
            disabled={!batchFile || batchLoading}
            className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-blue-600 hover:bg-blue-500 disabled:opacity-50 text-white text-xs font-semibold transition-colors"
          >
            {batchLoading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Upload className="w-4 h-4" />}
            <span>{batchLoading ? "Scoring CSV..." : "Score Batch CSV"}</span>
          </button>
        </form>

        {batchResult && (
          <div className="space-y-3 pt-2 border-t border-slate-800">
            <div className="flex flex-wrap gap-3 text-xs">
              <span className="glass-subtle px-3 py-1.5 text-slate-200">
                Scored: <strong>{batchResult.valid_rows_scored}</strong> / {batchResult.total_rows_received}
              </span>
              <span className="glass-subtle px-3 py-1.5 text-red-300">
                REVIEW: <strong>{batchResult.review_count}</strong>
              </span>
              <span className="glass-subtle px-3 py-1.5 text-emerald-300">
                LOW_RISK: <strong>{batchResult.low_risk_count}</strong>
              </span>
              <span className="glass-subtle px-3 py-1.5 text-amber-300">
                Invalid Skipped: <strong>{batchResult.invalid_rows_skipped}</strong>
              </span>
            </div>

            <div className="overflow-x-auto max-h-64">
              <table className="w-full text-left text-xs">
                <thead className="text-slate-400 border-b border-slate-800">
                  <tr>
                    <th className="py-2 pr-3">Row</th>
                    <th className="py-2 px-3">Transaction ID</th>
                    <th className="py-2 px-3">Amount</th>
                    <th className="py-2 px-3">Probability</th>
                    <th className="py-2 pl-3">Decision</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60">
                  {batchResult.results.slice(0, 50).map((r) => (
                    <tr key={r.transaction_id}>
                      <td className="py-2 pr-3 text-slate-400">#{r.row_index}</td>
                      <td className="py-2 px-3 font-mono text-slate-300">{r.transaction_id.slice(0, 12)}…</td>
                      <td className="py-2 px-3 text-white">${r.amount.toFixed(2)}</td>
                      <td className="py-2 px-3 text-sky-300">{(r.fraud_probability * 100).toFixed(2)}%</td>
                      <td className="py-2 pl-3">
                        <span
                          className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-full font-semibold ${
                            r.decision === "REVIEW"
                              ? "bg-red-500/15 text-red-300"
                              : "bg-emerald-500/15 text-emerald-300"
                          }`}
                        >
                          {r.decision === "REVIEW" ? <AlertTriangle className="w-3 h-3" /> : <CheckCircle2 className="w-3 h-3" />}
                          {r.decision}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
