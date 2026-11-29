import React from "react";
import { Activity, ShieldAlert, Target, DollarSign, Award, ArrowRight } from "lucide-react";
import { StatCard } from "../components/StatCard";
import { ModelComparisonChart } from "../charts/ModelComparisonChart";

export function OverviewPage({ overviewData, metricsData, onNavigate }) {
  const eda = overviewData.eda;
  const ds = eda.dataset_summary;
  const evalSummary = overviewData.evaluation_summary;
  const rec = overviewData.recommended_model_summary;
  const live = overviewData.live_scoring_summary;
  const allModels = Object.values(metricsData?.models || {});

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-white">Executive Overview</h2>
          <p className="text-sm text-slate-400 mt-1">
            Real evaluation results from chronological holdout split ({evalSummary.split_strategy}) and SQLite live scoring ledger.
          </p>
        </div>
        <button
          onClick={() => onNavigate("analysis")}
          className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-blue-600 hover:bg-blue-500 text-white text-sm font-semibold transition-colors shadow-glowBlue"
        >
          <span>Score a Transaction</span>
          <ArrowRight className="w-4 h-4" />
        </button>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <StatCard
          title="Transactions Analyzed"
          value={ds.total_transactions.toLocaleString()}
          subtitle={`Holdout test: ${evalSummary.test_size.toLocaleString()} · Live API scored: ${live.total_scored_transactions.toLocaleString()}`}
          icon={Activity}
          accent="blue"
        />
        <StatCard
          title="Fraud in Eval Dataset"
          value={evalSummary.test_fraud_count.toLocaleString()}
          subtitle={`Total dataset fraud: ${ds.fraudulent_transactions.toLocaleString()} (${ds.fraud_rate_pct}%)`}
          icon={ShieldAlert}
          accent="red"
        />
        <StatCard
          title="Fraud Detection Rate (Recall)"
          value={`${(rec.recall * 100).toFixed(2)}%`}
          subtitle={`${rec.display_name} · PR-AUC: ${(rec.pr_auc * 100).toFixed(2)}%`}
          icon={Target}
          accent="teal"
        />
        <StatCard
          title="Average Transaction Amount"
          value={`$${ds.average_amount.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`}
          subtitle={`Median: $${ds.median_amount.toFixed(2)} · Fraud mean: $${eda.amount_stats.fraudulent.mean.toFixed(2)}`}
          icon={DollarSign}
          accent="amber"
        />
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
        <div className="glass-card p-6 space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-base font-semibold text-white flex items-center gap-2">
              <Award className="w-5 h-5 text-blue-400" />
              <span>Recommended Model</span>
            </h3>
            <span className="px-2.5 py-1 rounded-full text-xs font-semibold bg-blue-500/15 text-blue-300 border border-blue-500/30">
              {rec.display_name}
            </span>
          </div>

          <div className="grid grid-cols-2 gap-3 text-sm">
            <div className="glass-subtle p-3">
              <p className="text-xs text-slate-400">PR-AUC (Primary)</p>
              <p className="text-xl font-bold text-blue-400 mt-0.5">{(rec.pr_auc * 100).toFixed(2)}%</p>
            </div>
            <div className="glass-subtle p-3">
              <p className="text-xs text-slate-400">ROC-AUC</p>
              <p className="text-xl font-bold text-sky-300 mt-0.5">{(rec.roc_auc * 100).toFixed(2)}%</p>
            </div>
            <div className="glass-subtle p-3">
              <p className="text-xs text-slate-400">Precision</p>
              <p className="text-xl font-bold text-emerald-400 mt-0.5">{(rec.precision * 100).toFixed(2)}%</p>
            </div>
            <div className="glass-subtle p-3">
              <p className="text-xs text-slate-400">F1-Score</p>
              <p className="text-xl font-bold text-white mt-0.5">{(rec.f1_score * 100).toFixed(2)}%</p>
            </div>
          </div>

          <p className="text-xs text-slate-400 leading-relaxed border-t border-slate-800 pt-3">
            {metricsData?.selection_rationale}
          </p>
        </div>

        <div className="glass-card p-6 xl:col-span-2 space-y-3">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-base font-semibold text-white">Model Performance Summary</h3>
              <p className="text-xs text-slate-400">Chronological holdout evaluation across all trained algorithms</p>
            </div>
            <button onClick={() => onNavigate("comparison")} className="text-xs text-blue-400 hover:text-blue-300 font-medium">
              Full Comparison →
            </button>
          </div>
          <ModelComparisonChart models={allModels} />
        </div>
      </div>

      <div className="glass-card p-5">
        <h3 className="text-sm font-semibold text-white mb-3">Dataset Validation & Integrity Report</h3>
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
          <div className="glass-subtle p-3">
            <span className="text-slate-400">Missing Values</span>
            <p className="text-base font-bold text-white mt-0.5">{eda.data_quality.missing_values_total.toLocaleString()}</p>
          </div>
          <div className="glass-subtle p-3">
            <span className="text-slate-400">Duplicate Records</span>
            <p className="text-base font-bold text-white mt-0.5">{eda.data_quality.duplicate_row_count.toLocaleString()}</p>
          </div>
          <div className="glass-subtle p-3">
            <span className="text-slate-400">Invalid Rows Dropped</span>
            <p className="text-base font-bold text-white mt-0.5">{eda.data_quality.invalid_records_dropped.toLocaleString()}</p>
          </div>
          <div className="glass-subtle p-3">
            <span className="text-slate-400">Imbalance Ratio</span>
            <p className="text-base font-bold text-amber-300 mt-0.5">
              {Math.round(eda.data_quality.imbalance_ratio_legit_to_fraud)}:1
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
