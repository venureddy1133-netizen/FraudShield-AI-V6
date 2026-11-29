import React from "react";
import { ResponsiveContainer, LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid } from "recharts";

export function RocCurveChart({ points = [], rocAuc }) {
  return (
    <div className="h-72 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={points} margin={{ top: 12, right: 18, left: 4, bottom: 14 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
          <XAxis dataKey="fpr" type="number" domain={[0, 1]} stroke="#94a3b8" fontSize={11} label={{ value: "False Positive Rate", position: "insideBottom", offset: -8, fill: "#94a3b8", fontSize: 11 }} />
          <YAxis dataKey="tpr" type="number" domain={[0, 1]} stroke="#94a3b8" fontSize={11} label={{ value: "True Positive Rate", angle: -90, position: "insideLeft", fill: "#94a3b8", fontSize: 11 }} />
          <Tooltip
            contentStyle={{ backgroundColor: "#0a1229", border: "1px solid #334155", borderRadius: "12px", color: "#f8fafc" }}
            formatter={(val) => [Number(val).toFixed(4), "TPR"]}
            labelFormatter={(label) => `FPR: ${Number(label).toFixed(4)}`}
          />
          <Line type="monotone" dataKey="tpr" name={`ROC (AUC=${rocAuc?.toFixed(4)})`} stroke="#38bdf8" strokeWidth={2.5} dot={false} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}

export function PrCurveChart({ points = [], prAuc }) {
  return (
    <div className="h-72 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={points} margin={{ top: 12, right: 18, left: 4, bottom: 14 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
          <XAxis dataKey="recall" type="number" domain={[0, 1]} stroke="#94a3b8" fontSize={11} label={{ value: "Recall", position: "insideBottom", offset: -8, fill: "#94a3b8", fontSize: 11 }} />
          <YAxis dataKey="precision" type="number" domain={[0, 1]} stroke="#94a3b8" fontSize={11} label={{ value: "Precision", angle: -90, position: "insideLeft", fill: "#94a3b8", fontSize: 11 }} />
          <Tooltip
            contentStyle={{ backgroundColor: "#0a1229", border: "1px solid #334155", borderRadius: "12px", color: "#f8fafc" }}
            formatter={(val) => [Number(val).toFixed(4), "Precision"]}
            labelFormatter={(label) => `Recall: ${Number(label).toFixed(4)}`}
          />
          <Line type="monotone" dataKey="precision" name={`PR (AUC=${prAuc?.toFixed(4)})`} stroke="#10b981" strokeWidth={2.5} dot={false} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
