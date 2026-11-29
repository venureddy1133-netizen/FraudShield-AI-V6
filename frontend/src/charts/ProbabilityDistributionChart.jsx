import React from "react";
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid, Legend } from "recharts";

export function ProbabilityDistributionChart({ data = [] }) {
  return (
    <div className="h-72 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data} margin={{ top: 12, right: 16, left: 4, bottom: 8 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
          <XAxis dataKey="range" stroke="#94a3b8" fontSize={11} />
          <YAxis stroke="#94a3b8" fontSize={11} scale="log" domain={[0.5, "auto"]} allowDataOverflow />
          <Tooltip contentStyle={{ backgroundColor: "#0a1229", border: "1px solid #334155", borderRadius: "12px", color: "#f8fafc" }} />
          <Legend wrapperStyle={{ fontSize: "12px" }} />
          <Bar dataKey="legitimate_count" name="Actual Legitimate (Log Scale)" fill="#3b82f6" radius={[4, 4, 0, 0]} />
          <Bar dataKey="fraud_count" name="Actual Fraud (Log Scale)" fill="#ef4444" radius={[4, 4, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
