import React, { useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { CheckCircle2, AlertCircle, X } from "lucide-react";

import { useFraudShieldData } from "./hooks/useFraudShieldData";
import { Sidebar } from "./components/Sidebar";
import { TopBar } from "./components/TopBar";
import { LoadingPanel, ErrorPanel, SetupRequiredPanel } from "./components/StatusBanner";

import { OverviewPage } from "./pages/OverviewPage";
import { FraudAnalyticsPage } from "./pages/FraudAnalyticsPage";
import { ModelComparisonPage } from "./pages/ModelComparisonPage";
import { TransactionAnalysisPage } from "./pages/TransactionAnalysisPage";
import { TransactionHistoryPage } from "./pages/TransactionHistoryPage";
import { ModelInsightsPage } from "./pages/ModelInsightsPage";

export default function App() {
  const [activeTab, setActiveTab] = useState("overview");
  const [mobileOpen, setMobileOpen] = useState(false);
  const [historyRefreshKey, setHistoryRefreshKey] = useState(0);

  const {
    health,
    modelsData,
    metricsData,
    overviewData,
    selectedModel,
    setSelectedModel,
    loading,
    retraining,
    error,
    toast,
    setToast,
    showToast,
    refreshAll,
    triggerRetrain,
  } = useFraudShieldData();

  const modelsReady = Boolean(health?.models_loaded && overviewData && metricsData);

  const renderPage = () => {
    if (loading) return <LoadingPanel />;
    if (error) return <ErrorPanel message={error} onRetry={refreshAll} />;
    if (!modelsReady) {
      return <SetupRequiredPanel health={health} onRetrain={triggerRetrain} retraining={retraining} />;
    }

    switch (activeTab) {
      case "overview":
        return <OverviewPage overviewData={overviewData} metricsData={metricsData} onNavigate={setActiveTab} />;
      case "analytics":
        return <FraudAnalyticsPage overviewData={overviewData} />;
      case "comparison":
        return <ModelComparisonPage metricsData={metricsData} selectedModel={selectedModel} onSelectModel={setSelectedModel} />;
      case "analysis":
        return (
          <TransactionAnalysisPage
            overviewData={overviewData}
            modelsData={modelsData}
            selectedModel={selectedModel}
            onShowToast={showToast}
            onPredictionCreated={() => setHistoryRefreshKey((k) => k + 1)}
          />
        );
      case "history":
        return <TransactionHistoryPage refreshTrigger={historyRefreshKey} onShowToast={showToast} />;
      case "insights":
        return <ModelInsightsPage metricsData={metricsData} selectedModel={selectedModel} />;
      default:
        return null;
    }
  };

  return (
    <div className="min-h-screen flex bg-navy-950 text-slate-100">
      <Sidebar
        activeTab={activeTab}
        onSelectTab={setActiveTab}
        mobileOpen={mobileOpen}
        onCloseMobile={() => setMobileOpen(false)}
      />

      <div className="flex-1 flex flex-col min-w-0">
        <TopBar
          health={health}
          modelsData={modelsData}
          selectedModel={selectedModel}
          onSelectModel={setSelectedModel}
          onRefresh={refreshAll}
          onRetrain={triggerRetrain}
          loading={loading}
          retraining={retraining}
          onOpenMobile={() => setMobileOpen(true)}
        />

        <main className="flex-1 p-4 sm:p-6 lg:p-8 max-w-[1440px] w-full mx-auto">
          <AnimatePresence mode="wait">
            <motion.div
              key={activeTab}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -6 }}
              transition={{ duration: 0.2 }}
            >
              {renderPage()}
            </motion.div>
          </AnimatePresence>
        </main>
      </div>

      <AnimatePresence>
        {toast && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 20 }}
            className={`fixed bottom-5 right-5 z-50 max-w-md flex items-center gap-3 px-4 py-3 rounded-xl border backdrop-blur-xl shadow-2xl text-sm ${
              toast.type === "error"
                ? "bg-red-950/90 border-red-500/50 text-red-100"
                : "bg-emerald-950/90 border-emerald-500/50 text-emerald-100"
            }`}
          >
            {toast.type === "error" ? (
              <AlertCircle className="w-4 h-4 text-red-400 shrink-0" />
            ) : (
              <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0" />
            )}
            <span className="flex-1">{toast.message}</span>
            <button onClick={() => setToast(null)} className="text-slate-300 hover:text-white">
              <X className="w-4 h-4" />
            </button>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
