import React from "react";
import { ResponsiveContainer, ComposedChart, Area, Line, XAxis, YAxis, Tooltip, CartesianGrid, Legend } from "recharts";

export function FraudOverTimeChart({ data = [] }) {
  return (
    <div className="h-72 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <ComposedChart data={data} margin={{ top: 12, right: 16, left: 4, bottom: 8 }}>
          <defs>
            <linearGradient id="fraudCountGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#ef4444" stopOpacity={0.45} />
              <stop offset="95%" stopColor="#ef4444" stopOpacity={0.02} />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
          <XAxis dataKey="label" stroke="#94a3b8" fontSize={11} interval="preserveStartEnd" />
          <YAxis yAxisId="left" stroke="#ef4444" fontSize={11} />
          <YAxis yAxisId="right" orientation="right" stroke="#38bdf8" fontSize={11} unit="%" />
          <Tooltip contentStyle={{ backgroundColor: "#0a1229", border: "1px solid #334155", borderRadius: "12px", color: "#f8fafc" }} />
          <Legend wrapperStyle={{ fontSize: "12px" }} />
          <Area yAxisId="left" type="monotone" dataKey="fraud_count" name="Fraud Count" stroke="#ef4444" fill="url(#fraudCountGrad)" strokeWidth={2} />
          <Line yAxisId="right" type="monotone" dataKey="fraud_rate_pct" name="Fraud Rate (%)" stroke="#38bdf8" strokeWidth={2} dot={{ r: 2.5 }} />
        </ComposedChart>
      </ResponsiveContainer>
    </div>
  );
}
