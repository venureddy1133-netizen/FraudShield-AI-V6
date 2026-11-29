import { useCallback, useEffect, useState } from "react";
import { api } from "../services/api";

export function useFraudShieldData() {
  const [health, setHealth] = useState(null);
  const [modelsData, setModelsData] = useState(null);
  const [metricsData, setMetricsData] = useState(null);
  const [overviewData, setOverviewData] = useState(null);
  const [selectedModel, setSelectedModel] = useState("");
  const [loading, setLoading] = useState(true);
  const [retraining, setRetraining] = useState(false);
  const [error, setError] = useState(null);
  const [toast, setToast] = useState(null);

  const showToast = useCallback((type, message) => {
    const id = Date.now();
    setToast({ type, message, id });
    setTimeout(() => {
      setToast((prev) => (prev && prev.id === id ? null : prev));
    }, 5000);
  }, []);

  const refreshAll = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const healthRes = await api.getHealth();
      setHealth(healthRes);

      if (!healthRes.models_loaded) {
        setModelsData(null);
        setMetricsData(null);
        setOverviewData(null);
        setLoading(false);
        return;
      }

      const [modelsRes, metricsRes, overviewRes] = await Promise.all([
        api.getModels(),
        api.getMetrics(),
        api.getAnalyticsOverview(),
      ]);

      setModelsData(modelsRes);
      setMetricsData(metricsRes);
      setOverviewData(overviewRes);
      setSelectedModel((prev) => {
        const available = (modelsRes.models || []).map((m) => m.model_id);
        if (prev && available.includes(prev)) return prev;
        return modelsRes.recommended_model || available[0] || "";
      });
    } catch (err) {
      setHealth(null);
      setError(err.message || "Failed to load FraudShield backend data.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refreshAll();
  }, [refreshAll]);

  const triggerRetrain = useCallback(async () => {
    setRetraining(true);
    setError(null);
    try {
      const res = await api.retrainModels({ cv_folds: 5, fast_mode: false });
      showToast("success", `Retraining complete. Recommended model: ${res.recommended_model}.`);
      await refreshAll();
    } catch (err) {
      showToast("error", err.message || "Retraining failed.");
    } finally {
      setRetraining(false);
    }
  }, [refreshAll, showToast]);

  return {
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
  };
}
