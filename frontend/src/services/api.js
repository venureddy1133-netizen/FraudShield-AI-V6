const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000").replace(/\/$/, "");

async function request(path, options = {}) {
  const url = `${API_BASE_URL}${path}`;
  let response;
  try {
    response = await fetch(url, {
      ...options,
      headers: {
        ...(options.body instanceof FormData ? {} : { "Content-Type": "application/json" }),
        ...(options.headers || {}),
      },
    });
  } catch (networkErr) {
    throw new Error(
      `Cannot connect to FraudShield API at ${API_BASE_URL}. Ensure FastAPI is running (uvicorn app.main:app --reload --port 8000).`
    );
  }

  const contentType = response.headers.get("content-type") || "";
  const payload = contentType.includes("application/json")
    ? await response.json()
    : await response.text();

  if (!response.ok) {
    const detail =
      typeof payload === "object" && payload !== null && payload.detail
        ? typeof payload.detail === "string"
          ? payload.detail
          : JSON.stringify(payload.detail)
        : `Request failed with status ${response.status}`;
    const err = new Error(detail);
    err.status = response.status;
    throw err;
  }

  return payload;
}

export const api = {
  baseUrl: API_BASE_URL,
  getHealth: () => request("/health"),
  getModels: () => request("/models"),
  getMetrics: () => request("/metrics"),
  getAnalyticsOverview: () => request("/analytics/overview"),
  getTransactions: (params = {}) => {
    const searchParams = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== null && v !== "") {
        searchParams.set(k, String(v));
      }
    });
    const qs = searchParams.toString();
    return request(`/transactions${qs ? `?${qs}` : ""}`);
  },
  getTransactionDetail: (id) => request(`/transactions/${encodeURIComponent(id)}`),
  getExplanation: (id) => request(`/explanations/${encodeURIComponent(id)}`),
  predictSingle: ({ features, model_id, threshold }) =>
    request("/predict", {
      method: "POST",
      body: JSON.stringify({ features, model_id: model_id || null, threshold }),
    }),
  predictBatch: ({ file, model_id, threshold }) => {
    const formData = new FormData();
    formData.append("file", file);
    const params = new URLSearchParams();
    if (model_id) params.set("model_id", model_id);
    if (threshold !== undefined && threshold !== null) params.set("threshold", String(threshold));
    const qs = params.toString();
    return request(`/predict/batch${qs ? `?${qs}` : ""}`, {
      method: "POST",
      body: formData,
    });
  },
  retrainModels: ({ cv_folds = 5, fast_mode = false } = {}) =>
    request("/admin/retrain", {
      method: "POST",
      body: JSON.stringify({ cv_folds, fast_mode }),
    }),
  getShapPlotUrl: (modelId) => `${API_BASE_URL}/insights/shap-plot/${encodeURIComponent(modelId)}`,
};
