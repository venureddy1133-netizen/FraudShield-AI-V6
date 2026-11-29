import React, { useEffect, useState } from "react";
import { api } from "../services/api";
import { ShapContributionChart } from "../charts/ShapContributionChart";
import { ConfusionMatrixGrid } from "../charts/ConfusionMatrixGrid";
import { RocCurveChart, PrCurveChart } from "../charts/RocPrCurvesChart";

export function ModelInsightsPage({ metricsData, selectedModel }) {
  const [plotError, setPlotError] = useState(false);

  const activeId = selectedModel || metricsData.recommended_model;

  useEffect(() => {
    setPlotError(false);
  }, [activeId]);

  const modelMetrics = metricsData.models?.[activeId];
  const globalShap = metricsData.shap_global?.[activeId];

  if (!modelMetrics) {
    return (
      <div className="glass-card p-6 text-sm text-slate-300">
        No metrics available for selected model.
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-white">Model Insights · {modelMetrics.display_name}</h2>
          <p className="text-sm text-slate-400 mt-1">
            Global SHAP attributions, confusion matrix at threshold {modelMetrics.recommended_threshold.toFixed(2)}, and actual holdout PR & ROC curves.
          </p>
        </div>
        <div className="flex flex-wrap gap-2 text-xs">
          <span className="glass-subtle px-3 py-1.5 text-blue-300">
            PR-AUC: <strong>{(modelMetrics.pr_auc * 100).toFixed(2)}%</strong>
          </span>
          <span className="glass-subtle px-3 py-1.5 text-sky-300">
            ROC-AUC: <strong>{(modelMetrics.roc_auc * 100).toFixed(2)}%</strong>
          </span>
          <span className="glass-subtle px-3 py-1.5 text-emerald-300">
            F1: <strong>{(modelMetrics.f1_score * 100).toFixed(2)}%</strong>
          </span>
        </div>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-12 gap-6">
        <div className="glass-card p-6 xl:col-span-7 space-y-2">
          <h3 className="text-base font-semibold text-white">Global SHAP Feature Importance (Mean |SHAP|)</h3>
          <p className="text-xs text-slate-400">
            Top 15 features ranked by average absolute attribution across {globalShap?.sample_size || 0} evaluated holdout transactions
          </p>
          <ShapContributionChart contributions={globalShap?.feature_importance || []} mode="global" />
        </div>

        <div className="glass-card p-6 xl:col-span-5 space-y-4">
          <div>
            <h3 className="text-base font-semibold text-white">Holdout Confusion Matrix</h3>
            <p className="text-xs text-slate-400">
              Evaluated on {modelMetrics.test_set_size.toLocaleString()} future transactions ({modelMetrics.test_fraud_count} actual frauds)
            </p>
          </div>
          <ConfusionMatrixGrid
            cm={modelMetrics.confusion_matrix}
            fpr={modelMetrics.false_positive_rate}
            fnr={modelMetrics.false_negative_rate}
          />
          <p className="text-xs text-slate-400 glass-subtle p-3 leading-relaxed">
            {metricsData.attribution_disclaimer}
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
        <div className="glass-card p-6 space-y-2">
          <h3 className="text-base font-semibold text-white">
            Precision–Recall Curve (PR-AUC: {(modelMetrics.pr_auc * 100).toFixed(2)}%)
          </h3>
          <p className="text-xs text-slate-400">Primary rare-event performance curve for imbalanced fraud detection</p>
          <PrCurveChart points={modelMetrics.pr_curve} prAuc={modelMetrics.pr_auc} />
        </div>

        <div className="glass-card p-6 space-y-2">
          <h3 className="text-base font-semibold text-white">
            ROC Curve (ROC-AUC: {(modelMetrics.roc_auc * 100).toFixed(2)}%)
          </h3>
          <p className="text-xs text-slate-400">True Positive Rate vs. False Positive Rate across decision thresholds</p>
          <RocCurveChart points={modelMetrics.roc_curve} rocAuc={modelMetrics.roc_auc} />
        </div>
      </div>

      <div className="glass-card p-6 space-y-3">
        <div>
          <h3 className="text-base font-semibold text-white">SHAP Summary Beeswarm Plot ({modelMetrics.display_name})</h3>
          <p className="text-xs text-slate-400">
            Generated directly via <code className="text-blue-300">shap.summary_plot</code> during model training
          </p>
        </div>
        {!plotError ? (
          <div className="rounded-xl overflow-hidden bg-white p-3 max-w-4xl">
            <img
              key={activeId}
              src={api.getShapPlotUrl(activeId)}
              alt={`SHAP summary plot for ${modelMetrics.display_name}`}
              className="w-full h-auto"
              onError={() => setPlotError(true)}
            />
          </div>
        ) : (
          <p className="text-xs text-slate-400 glass-subtle p-4">
            SHAP summary plot image is not available for {modelMetrics.display_name}. Retrain models to regenerate plots.
          </p>
        )}
      </div>
    </div>
  );
}
