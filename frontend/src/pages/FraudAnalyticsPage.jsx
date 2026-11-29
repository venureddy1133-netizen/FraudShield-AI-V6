import React from "react";
import { ClassDistributionChart } from "../charts/ClassDistributionChart";
import { FraudOverTimeChart } from "../charts/FraudOverTimeChart";
import { AmountDistributionChart } from "../charts/AmountDistributionChart";
import { ProbabilityDistributionChart } from "../charts/ProbabilityDistributionChart";

export function FraudAnalyticsPage({ overviewData }) {
  const eda = overviewData.eda;
  const probDist = overviewData.probability_distribution || [];
  const topCorr = eda.top_correlations_with_class || [];

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-white">Fraud Analytics</h2>
        <p className="text-sm text-slate-400 mt-1">
          Exploratory distributions computed directly from <code className="text-blue-300">creditcard.csv</code> and holdout model probabilities.
        </p>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
        <div className="glass-card p-6 space-y-2">
          <h3 className="text-base font-semibold text-white">Legitimate vs. Fraudulent Distribution</h3>
          <p className="text-xs text-slate-400">Log-scale transaction counts highlighting severe class imbalance</p>
          <ClassDistributionChart data={eda.class_distribution} />
        </div>

        <div className="glass-card p-6 space-y-2">
          <h3 className="text-base font-semibold text-white">Fraud Trends Over Time</h3>
          <p className="text-xs text-slate-400">Fraud volume and fraud rate (%) across chronological elapsed-hour buckets</p>
          <FraudOverTimeChart data={eda.time_trends} />
        </div>

        <div className="glass-card p-6 space-y-2">
          <h3 className="text-base font-semibold text-white">Transaction Amount Distribution</h3>
          <p className="text-xs text-slate-400">Relative percentage share of legitimate vs. fraudulent transactions by dollar bucket</p>
          <AmountDistributionChart data={eda.amount_distribution} />
        </div>

        <div className="glass-card p-6 space-y-2">
          <h3 className="text-base font-semibold text-white">Holdout Fraud Probability Distribution</h3>
          <p className="text-xs text-slate-400">
            Predicted probability separation by actual class ({overviewData.recommended_model_summary.display_name})
          </p>
          <ProbabilityDistributionChart data={probDist} />
        </div>
      </div>

      <div className="glass-card p-6 space-y-4">
        <div>
          <h3 className="text-base font-semibold text-white">Strongest Linear Correlations with Fraud Class</h3>
          <p className="text-xs text-slate-400">Pearson correlation coefficients between anonymized PCA features and Class</p>
        </div>
        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-3">
          {topCorr.slice(0, 10).map((item) => (
            <div key={item.feature} className="glass-subtle p-3">
              <p className="text-xs font-semibold text-slate-300">{item.feature}</p>
              <p className={`text-lg font-bold mt-1 ${item.correlation < 0 ? "text-red-400" : "text-blue-400"}`}>
                {item.correlation > 0 ? "+" : ""}
                {item.correlation.toFixed(4)}
              </p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
