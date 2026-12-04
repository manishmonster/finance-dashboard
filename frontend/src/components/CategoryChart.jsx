import { Cell, Pie, PieChart, ResponsiveContainer, Tooltip } from "recharts";
import { formatPlain, sumCents } from "../format.js";

const COLORS = ["#4a78e8", "#e8743b", "#2fa37a", "#c14a9b", "#e0b23a", "#7a62d9", "#8a94a6"];
const MAX_SLICES = 6; // the biggest 6 categories, everything else becomes "Other"

function toSlices(rows) {
  const top = rows.slice(0, MAX_SLICES);
  const rest = rows.slice(MAX_SLICES);
  const slices = top.map((r) => ({ name: r.category, value: Number(r.total), percent: Number(r.percent) }));
  if (rest.length > 0) {
    slices.push({
      name: "Other",
      value: sumCents(rest.map((r) => r.total)) / 100,
      percent: rest.reduce((sum, r) => sum + Number(r.percent), 0),
    });
  }
  return slices;
}

// `rows` comes from /reports/by-category, already sorted biggest first.
export default function CategoryChart({ rows }) {
  const slices = toSlices(rows);

  return (
    <div className="category-layout">
      <div className="pie-box">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie
              data={slices}
              dataKey="value"
              nameKey="name"
              innerRadius="55%"
              outerRadius="85%"
              paddingAngle={2}
              stroke="var(--card)"
            >
              {slices.map((slice, i) => (
                <Cell key={slice.name} fill={COLORS[i % COLORS.length]} />
              ))}
            </Pie>
            <Tooltip
              formatter={(value, name) => [formatPlain(value), name]}
              contentStyle={{ background: "var(--card)", border: "1px solid var(--border)", borderRadius: 8, color: "var(--text)" }}
              itemStyle={{ color: "var(--text)" }}
            />
          </PieChart>
        </ResponsiveContainer>
      </div>

      <ul className="legend-list">
        {slices.map((slice, i) => (
          <li key={slice.name}>
            <span className="dot" style={{ background: COLORS[i % COLORS.length] }} />
            <span className="grow">{slice.name}</span>
            <span className="amount">{formatPlain(slice.value)}</span>
            <span className="pct">{slice.percent.toFixed(1)}%</span>
          </li>
        ))}
      </ul>
    </div>
  );
}
