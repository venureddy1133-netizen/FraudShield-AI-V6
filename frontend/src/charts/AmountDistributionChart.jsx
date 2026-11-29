import React from "react";
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid, Legend } from "recharts";

export function AmountDistributionChart({ data = [] }) {
  return (
    <div className="h-72 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data} margin={{ top: 12, right: 16, left: 4, bottom: 8 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
          <XAxis dataKey="bucket" stroke="#94a3b8" fontSize={11} />
          <YAxis stroke="#94a3b8" fontSize={11} unit="%" />
          <Tooltip
            contentStyle={{ backgroundColor: "#0a1229", border: "1px solid #334155", borderRadius: "12px", color: "#f8fafc" }}
            formatter={(val, name) => [`${Number(val).toFixed(2)}%`, name]}
          />
          <Legend wrapperStyle={{ fontSize: "12px" }} />
          <Bar dataKey="legitimate_pct" name="Legitimate Share (%)" fill="#10b981" radius={[5, 5, 0, 0]} />
          <Bar dataKey="fraud_pct" name="Fraud Share (%)" fill="#ef4444" radius={[5, 5, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
