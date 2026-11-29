import React from "react";
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid, Cell } from "recharts";

export function ClassDistributionChart({ data = [] }) {
  return (
    <div className="h-72 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data} margin={{ top: 12, right: 16, left: 8, bottom: 8 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
          <XAxis dataKey="label" stroke="#94a3b8" fontSize={12} />
          <YAxis stroke="#94a3b8" fontSize={12} scale="log" domain={[1, "auto"]} allowDataOverflow />
          <Tooltip
            contentStyle={{ backgroundColor: "#0a1229", border: "1px solid #334155", borderRadius: "12px", color: "#f8fafc" }}
            formatter={(value, _name, item) => [`${Number(value).toLocaleString()} (${item.payload.percentage}%)`, "Transactions"]}
          />
          <Bar dataKey="count" radius={[8, 8, 0, 0]} maxBarSize={72}>
            {data.map((entry) => (
              <Cell key={entry.label} fill={entry.class_value === 1 ? "#ef4444" : "#10b981"} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
