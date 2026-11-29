import React from "react";
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid, Legend } from "recharts";

export function ModelComparisonChart({ models = [] }) {
  const chartData = models.map((m) => ({
    name: m.display_name,
    Precision: Number((m.precision * 100).toFixed(2)),
    Recall: Number((m.recall * 100).toFixed(2)),
    "F1-Score": Number((m.f1_score * 100).toFixed(2)),
    "PR-AUC": Number((m.pr_auc * 100).toFixed(2)),
  }));

  return (
    <div className="h-80 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={chartData} margin={{ top: 16, right: 16, left: 4, bottom: 8 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
          <XAxis dataKey="name" stroke="#cbd5e1" fontSize={12} />
          <YAxis stroke="#94a3b8" fontSize={12} domain={[0, 100]} unit="%" />
          <Tooltip
            contentStyle={{ backgroundColor: "#0a1229", border: "1px solid #334155", borderRadius: "12px", color: "#f8fafc" }}
            formatter={(val) => [`${val}%`]}
          />
          <Legend wrapperStyle={{ fontSize: "12px" }} />
          <Bar dataKey="PR-AUC" fill="#3b82f6" radius={[5, 5, 0, 0]} />
          <Bar dataKey="F1-Score" fill="#14b8a6" radius={[5, 5, 0, 0]} />
          <Bar dataKey="Precision" fill="#a855f7" radius={[5, 5, 0, 0]} />
          <Bar dataKey="Recall" fill="#f59e0b" radius={[5, 5, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
