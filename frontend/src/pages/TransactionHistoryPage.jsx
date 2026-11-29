import React, { useCallback, useEffect, useState } from "react";
import { Search, Eye, X, Loader2, RefreshCw } from "lucide-react";
import { api } from "../services/api";
import { ShapContributionChart } from "../charts/ShapContributionChart";

export function TransactionHistoryPage({ refreshTrigger, onShowToast }) {
  const [items, setItems] = useState([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [decisionFilter, setDecisionFilter] = useState("");
  const [modelFilter, setModelFilter] = useState("");
  const [offset, setOffset] = useState(0);
  const limit = 20;

  const [selectedExp, setSelectedExp] = useState(null);
  const [loadingExp, setLoadingExp] = useState(false);

  const fetchTransactions = useCallback(async () => {
    setLoading(true);
    try {
      const res = await api.getTransactions({
        search: search || undefined,
        decision: decisionFilter || undefined,
        model_id: modelFilter || undefined,
        limit,
        offset,
      });
      setItems(res.items || []);
      setTotal(res.total || 0);
    } catch (err) {
      onShowToast("error", err.message || "Failed to load transaction history.");
    } finally {
      setLoading(false);
    }
  }, [search, decisionFilter, modelFilter, offset, onShowToast]);

  useEffect(() => {
    fetchTransactions();
  }, [fetchTransactions, refreshTrigger]);

  const inspectExplanation = async (txId) => {
    setLoadingExp(true);
    try {
      const exp = await api.getExplanation(txId);
      setSelectedExp(exp);
    } catch (err) {
      onShowToast("error", err.message || "Could not load SHAP explanation.");
    } finally {
      setLoadingExp(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-white">Transaction History</h2>
          <p className="text-sm text-slate-400 mt-1">
            SQLite ledger of analyzed transactions ({total.toLocaleString()} stored records). Click any row to inspect its persisted SHAP explanation.
          </p>
        </div>

        <button
          onClick={fetchTransactions}
          className="inline-flex items-center gap-2 px-3.5 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 border border-slate-700 text-xs font-semibold text-slate-200"
        >
          <RefreshCw className={`w-3.5 h-3.5 ${loading ? "animate-spin" : ""}`} />
          <span>Reload Ledger</span>
        </button>
      </div>

      <div className="glass-card p-4 flex flex-wrap items-center gap-3">
        <div className="relative flex-1 min-w-[200px]">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
          <input
            type="text"
            placeholder="Search by Transaction ID..."
            value={search}
            onChange={(e) => {
              setOffset(0);
              setSearch(e.target.value);
            }}
            className="w-full pl-9 pr-3 py-2 rounded-xl bg-navy-950/90 border border-slate-700 text-xs sm:text-sm text-white focus:border-blue-500 focus:outline-none"
          />
        </div>

        <select
          value={decisionFilter}
          onChange={(e) => {
            setOffset(0);
            setDecisionFilter(e.target.value);
          }}
          className="rounded-xl bg-navy-950/90 border border-slate-700 px-3 py-2 text-xs sm:text-sm text-slate-200 focus:outline-none"
        >
          <option value="">All Decisions</option>
          <option value="REVIEW">REVIEW</option>
          <option value="LOW_RISK">LOW_RISK</option>
        </select>

        <select
          value={modelFilter}
          onChange={(e) => {
            setOffset(0);
            setModelFilter(e.target.value);
          }}
          className="rounded-xl bg-navy-950/90 border border-slate-700 px-3 py-2 text-xs sm:text-sm text-slate-200 focus:outline-none"
        >
          <option value="">All Models</option>
          <option value="xgboost">XGBoost</option>
          <option value="random_forest">Random Forest</option>
          <option value="logistic_regression">Logistic Regression</option>
        </select>
      </div>

      <div className="glass-card p-6 overflow-x-auto">
        {loading ? (
          <div className="py-12 flex items-center justify-center gap-2 text-slate-400 text-sm">
            <Loader2 className="w-5 h-5 animate-spin text-blue-400" />
            <span>Loading persisted transactions...</span>
          </div>
        ) : items.length === 0 ? (
          <div className="py-12 text-center space-y-2">
            <p className="text-sm font-semibold text-slate-300">No analyzed transactions found</p>
            <p className="text-xs text-slate-400">
              Score a single transaction or upload a CSV batch in the Transaction Analysis tab to populate history.
            </p>
          </div>
        ) : (
          <>
            <table className="w-full text-left text-xs sm:text-sm min-w-[740px]">
              <thead>
                <tr className="border-b border-slate-800 text-xs uppercase tracking-wider text-slate-400">
                  <th className="py-3 pr-3">Transaction ID</th>
                  <th className="py-3 px-3">Amount</th>
                  <th className="py-3 px-3">Prediction</th>
                  <th className="py-3 px-3">Fraud Probability</th>
                  <th className="py-3 px-3">Model Used</th>
                  <th className="py-3 px-3">Timestamp</th>
                  <th className="py-3 pl-3">SHAP</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60">
                {items.map((tx) => (
                  <tr key={tx.id} className="hover:bg-slate-800/35 transition-colors">
                    <td className="py-3 pr-3 font-mono text-xs text-slate-300">{tx.id.slice(0, 14)}…</td>
                    <td className="py-3 px-3 font-semibold text-white">${tx.amount.toFixed(2)}</td>
                    <td className="py-3 px-3">
                      <span
                        className={`px-2.5 py-1 rounded-full text-xs font-bold ${
                          tx.decision === "REVIEW"
                            ? "bg-red-500/15 text-red-300 border border-red-500/35"
                            : "bg-emerald-500/15 text-emerald-300 border border-emerald-500/35"
                        }`}
                      >
                        {tx.decision}
                      </span>
                    </td>
                    <td className="py-3 px-3 font-semibold text-sky-300">
                      {(tx.fraud_probability * 100).toFixed(2)}%
                    </td>
                    <td className="py-3 px-3 text-slate-300">{tx.model_id}</td>
                    <td className="py-3 px-3 text-xs text-slate-400">
                      {new Date(tx.created_at).toLocaleString()}
                    </td>
                    <td className="py-3 pl-3">
                      <button
                        onClick={() => inspectExplanation(tx.id)}
                        className="inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg bg-blue-500/15 hover:bg-blue-500/25 text-blue-300 text-xs font-semibold transition-colors"
                      >
                        <Eye className="w-3.5 h-3.5" />
                        <span>Explain</span>
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>

            <div className="flex items-center justify-between pt-4 mt-4 border-t border-slate-800 text-xs text-slate-400">
              <span>
                Showing {offset + 1}–{Math.min(offset + limit, total)} of {total}
              </span>
              <div className="flex items-center gap-2">
                <button
                  onClick={() => setOffset((o) => Math.max(0, o - limit))}
                  disabled={offset === 0}
                  className="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 disabled:opacity-40 text-slate-200"
                >
                  Previous
                </button>
                <button
                  onClick={() => setOffset((o) => o + limit)}
                  disabled={offset + limit >= total}
                  className="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 disabled:opacity-40 text-slate-200"
                >
                  Next
                </button>
              </div>
            </div>
          </>
        )}
      </div>

      {(loadingExp || selectedExp) && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/70 backdrop-blur-sm">
          <div className="glass-card w-full max-w-3xl max-h-[90vh] overflow-y-auto p-6 space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="text-lg font-bold text-white">Persisted SHAP Transaction Explanation</h3>
              <button
                onClick={() => setSelectedExp(null)}
                className="p-1.5 rounded-lg bg-slate-800 text-slate-300 hover:text-white"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            {loadingExp ? (
              <div className="py-10 flex items-center justify-center gap-2 text-slate-300">
                <Loader2 className="w-5 h-5 animate-spin text-blue-400" />
                <span>Fetching SHAP explanation...</span>
              </div>
            ) : (
              selectedExp && (
                <>
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
                    <div className="glass-subtle p-3">
                      <p className="text-slate-400">Decision</p>
                      <p className={`font-bold mt-0.5 ${selectedExp.decision === "REVIEW" ? "text-red-400" : "text-emerald-400"}`}>
                        {selectedExp.decision}
                      </p>
                    </div>
                    <div className="glass-subtle p-3">
                      <p className="text-slate-400">Probability</p>
                      <p className="font-bold text-white mt-0.5">{(selectedExp.fraud_probability * 100).toFixed(2)}%</p>
                    </div>
                    <div className="glass-subtle p-3">
                      <p className="text-slate-400">Model</p>
                      <p className="font-bold text-blue-300 mt-0.5">{selectedExp.model_id}</p>
                    </div>
                    <div className="glass-subtle p-3">
                      <p className="text-slate-400">Base Value</p>
                      <p className="font-bold text-slate-200 mt-0.5">{selectedExp.base_value.toFixed(4)}</p>
                    </div>
                  </div>

                  <ShapContributionChart contributions={selectedExp.top_contributions} mode="local" />

                  <p className="text-xs text-slate-400 glass-subtle p-3 leading-relaxed">
                    {selectedExp.attribution_disclaimer}
                  </p>
                </>
              )
            )}
          </div>
        </div>
      )}
    </div>
  );
}
