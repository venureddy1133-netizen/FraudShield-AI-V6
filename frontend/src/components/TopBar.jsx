import React from "react";
import { Menu, RefreshCw, Cpu, CheckCircle2, AlertTriangle, WifiOff } from "lucide-react";

export function TopBar({
  health,
  modelsData,
  selectedModel,
  onSelectModel,
  onRefresh,
  onRetrain,
  loading,
  retraining,
  onOpenMobile,
}) {
  const models = modelsData?.models || [];
  const isOnline = Boolean(health);
  const modelsLoaded = Boolean(health?.models_loaded);

  return (
    <header className="sticky top-0 z-30 bg-navy-950/80 backdrop-blur-xl border-b border-slate-800/80 px-4 lg:px-8 py-3.5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          <button
            onClick={onOpenMobile}
            className="lg:hidden p-2 rounded-lg bg-slate-900 border border-slate-700 text-slate-300 hover:text-white"
            aria-label="Open navigation"
          >
            <Menu className="w-5 h-5" />
          </button>

          <div
            className={`inline-flex items-center gap-2 px-3 py-1.5 rounded-full text-xs font-medium border ${
              !isOnline
                ? "bg-red-500/10 border-red-500/30 text-red-300"
                : modelsLoaded
                ? "bg-emerald-500/10 border-emerald-500/30 text-emerald-300"
                : "bg-amber-500/10 border-amber-500/30 text-amber-300"
            }`}
          >
            {!isOnline ? (
              <>
                <WifiOff className="w-3.5 h-3.5" />
                <span>API Offline</span>
              </>
            ) : modelsLoaded ? (
              <>
                <CheckCircle2 className="w-3.5 h-3.5" />
                <span>API Connected · {health.loaded_models.length} Models Ready</span>
              </>
            ) : (
              <>
                <AlertTriangle className="w-3.5 h-3.5" />
                <span>API Connected · Models Not Trained</span>
              </>
            )}
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          {models.length > 0 && (
            <div className="flex items-center gap-2 bg-slate-900/90 border border-slate-700/80 rounded-xl px-3 py-1.5">
              <Cpu className="w-4 h-4 text-blue-400 shrink-0" />
              <select
                value={selectedModel}
                onChange={(e) => onSelectModel(e.target.value)}
                className="bg-transparent text-xs sm:text-sm text-slate-100 focus:outline-none cursor-pointer"
                aria-label="Select ML Model"
              >
                {models.map((m) => (
                  <option key={m.model_id} value={m.model_id} className="bg-navy-900 text-slate-100">
                    {m.display_name}
                    {m.is_recommended ? " (Recommended)" : ""}
                  </option>
                ))}
              </select>
            </div>
          )}

          <button
            onClick={onRetrain}
            disabled={!isOnline || retraining}
            className="inline-flex items-center gap-2 px-3.5 py-2 rounded-xl text-xs sm:text-sm font-medium bg-blue-600 hover:bg-blue-500 disabled:opacity-50 disabled:cursor-not-allowed text-white transition-colors"
          >
            <RefreshCw className={`w-4 h-4 ${retraining ? "animate-spin" : ""}`} />
            <span>{retraining ? "Training..." : "Retrain Models"}</span>
          </button>

          <button
            onClick={onRefresh}
            disabled={loading}
            className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl text-xs sm:text-sm font-medium bg-slate-800/80 hover:bg-slate-700 border border-slate-700 text-slate-200 transition-colors"
            title="Refresh metrics and health status"
          >
            <RefreshCw className={`w-4 h-4 ${loading ? "animate-spin" : ""}`} />
            <span className="hidden sm:inline">Refresh</span>
          </button>
        </div>
      </div>
    </header>
  );
}
