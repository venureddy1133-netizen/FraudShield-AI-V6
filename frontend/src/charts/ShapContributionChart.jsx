import React from "react";
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid, Cell, ReferenceLine } from "recharts";

export function ShapContributionChart({ contributions = [], mode = "local" }) {
  const data =
    mode === "global"
      ? contributions.slice(0, 15).map((item) => ({ feature: item.feature, value: Number(item.mean_abs_shap) }))
      : contributions.slice(0, 10).map((item) => ({
          feature: item.feature,
          value: Number(item.shap_value),
          rawValue: item.feature_value,
        }));

  return (
    <div className="h-80 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data} layout="vertical" margin={{ top: 8, right: 24, left: 24, bottom: 8 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" horizontal={false} />
          <XAxis type="number" stroke="#94a3b8" fontSize={11} />
          <YAxis type="category" dataKey="feature" stroke="#cbd5e1" fontSize={12} width={58} />
          <ReferenceLine x={0} stroke="#64748b" />
          <Tooltip
            contentStyle={{ backgroundColor: "#0a1229", border: "1px solid #334155", borderRadius: "12px", color: "#f8fafc" }}
            formatter={(val, _name, item) => {
              if (mode === "global") return [Number(val).toFixed(5), "Mean |SHAP|"];
              return [`${Number(val) >= 0 ? "+" : ""}${Number(val).toFixed(5)} (input=${item.payload?.rawValue})`, "SHAP Attribution"];
            }}
          />
          <Bar dataKey="value" radius={[4, 4, 4, 4]}>
            {data.map((entry) => (
              <Cell key={entry.feature} fill={mode === "global" ? "#38bdf8" : entry.value >= 0 ? "#ef4444" : "#10b981"} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
