import React from "react";
import { Award, CheckCircle2 } from "lucide-react";
import { ModelComparisonChart } from "../charts/ModelComparisonChart";

export function ModelComparisonPage({ metricsData, selectedModel, onSelectModel }) {
  const models = Object.values(metricsData.models || {});
  const recommendedId = metricsData.recommended_model;

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-white">Model Comparison</h2>
        <p className="text-sm text-slate-400 mt-1">
          Side-by-side chronological holdout evaluation ({metricsData.split_strategy}). Accuracy is excluded as a primary metric due to extreme class imbalance.
        </p>
      </div>

      <div className="glass-card p-5 border-blue-500/35 flex items-start gap-3">
        <Award className="w-5 h-5 text-blue-400 shrink-0 mt-0.5" />
        <div className="text-sm text-slate-300 leading-relaxed">
          <span className="font-semibold text-white">Documented Model Selection Strategy: </span>
          {metricsData.selection_rationale}
        </div>
      </div>

      <div className="glass-card p-6 space-y-2">
        <h3 className="text-base font-semibold text-white">Precision, Recall, F1-Score & PR-AUC Comparison</h3>
        <p className="text-xs text-slate-400">Evaluated on identical unseen future chronological holdout transactions</p>
        <ModelComparisonChart models={models} />
      </div>

      <div className="glass-card p-6 overflow-x-auto">
        <h3 className="text-base font-semibold text-white mb-4">Complete Holdout & Cross-Validation Metrics</h3>
        <table className="w-full text-left text-sm border-collapse min-w-[780px]">
          <thead>
            <tr className="border-b border-slate-800 text-xs uppercase tracking-wider text-slate-400">
              <th className="py-3 pr-4">Model</th>
              <th className="py-3 px-3">PR-AUC</th>
              <th className="py-3 px-3">ROC-AUC</th>
              <th className="py-3 px-3">Precision</th>
              <th className="py-3 px-3">Recall</th>
              <th className="py-3 px-3">F1-Score</th>
              <th className="py-3 px-3">FPR</th>
              <th className="py-3 px-3">FNR</th>
              <th className="py-3 px-3">CV PR-AUC</th>
              <th className="py-3 pl-3">Action</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/70">
            {models.map((m) => {
              const isRec = m.model_id === recommendedId;
              const isActive = m.model_id === selectedModel;
              return (
                <tr key={m.model_id} className="hover:bg-slate-800/35 transition-colors">
                  <td className="py-3.5 pr-4 font-semibold text-white">
                    <div className="flex items-center gap-2">
                      <span>{m.display_name}</span>
                      {isRec && (
                        <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-blue-500/20 text-blue-300 border border-blue-500/40">
                          RECOMMENDED
                        </span>
                      )}
                    </div>
                  </td>
                  <td className="py-3.5 px-3 font-bold text-blue-400">{(m.pr_auc * 100).toFixed(2)}%</td>
                  <td className="py-3.5 px-3 text-slate-200">{(m.roc_auc * 100).toFixed(2)}%</td>
                  <td className="py-3.5 px-3 text-emerald-300">{(m.precision * 100).toFixed(2)}%</td>
                  <td className="py-3.5 px-3 text-amber-300">{(m.recall * 100).toFixed(2)}%</td>
                  <td className="py-3.5 px-3 text-white font-semibold">{(m.f1_score * 100).toFixed(2)}%</td>
                  <td className="py-3.5 px-3 text-slate-300">{(m.false_positive_rate * 100).toFixed(4)}%</td>
                  <td className="py-3.5 px-3 text-red-300">{(m.false_negative_rate * 100).toFixed(2)}%</td>
                  <td className="py-3.5 px-3 text-slate-300">
                    {m.cv_summary?.mean_pr_auc !== undefined
                      ? `${(m.cv_summary.mean_pr_auc * 100).toFixed(2)}% ± ${(m.cv_summary.std_pr_auc * 100).toFixed(2)}%`
                      : "—"}
                  </td>
                  <td className="py-3.5 pl-3">
                    <button
                      onClick={() => onSelectModel(m.model_id)}
                      className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold transition-colors ${
                        isActive
                          ? "bg-emerald-500/20 text-emerald-300 border border-emerald-500/40"
                          : "bg-slate-800 hover:bg-blue-600 text-slate-200"
                      }`}
                    >
                      {isActive && <CheckCircle2 className="w-3.5 h-3.5" />}
                      <span>{isActive ? "Active" : "Select"}</span>
                    </button>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
