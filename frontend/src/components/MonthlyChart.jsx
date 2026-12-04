import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { formatCompact, formatPlain, monthLabel } from "../format.js";

const tick = { fill: "var(--muted)", fontSize: 12 };

export default function MonthlyChart({ rows }) {
  // Recharts wants plain numbers; the API sends strings like "150.50".
  const data = rows.map((r) => ({
    month: monthLabel(r.month),
    Income: Number(r.income),
    Expenses: Number(r.expenses),
  }));

  return (
    <div className="chart-box">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data} margin={{ top: 8, right: 8, left: 0, bottom: 0 }}>
          <CartesianGrid stroke="var(--border)" strokeDasharray="3 3" vertical={false} />
          <XAxis dataKey="month" tick={tick} stroke="var(--border)" />
          <YAxis tick={tick} stroke="var(--border)" width={56} tickFormatter={formatCompact} />
          <Tooltip
            formatter={(value) => formatPlain(value)}
            contentStyle={{ background: "var(--card)", border: "1px solid var(--border)", borderRadius: 8, color: "var(--text)" }}
            labelStyle={{ color: "var(--text)" }}
            cursor={{ fill: "var(--border)", opacity: 0.3 }}
          />
          <Legend formatter={(name) => <span style={{ color: "var(--text)" }}>{name}</span>} />
          <Bar dataKey="Income" fill="var(--income)" radius={[4, 4, 0, 0]} />
          <Bar dataKey="Expenses" fill="var(--expense)" radius={[4, 4, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
