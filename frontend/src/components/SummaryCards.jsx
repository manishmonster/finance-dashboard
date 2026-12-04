import { formatCents, sumCents } from "../format.js";

function Stat({ label, value, tone }) {
  return (
    <div className={`stat ${tone}`}>
      <div className="label">{label}</div>
      <div className="value">{value}</div>
    </div>
  );
}

// `rows` is the monthly summary from the API: [{ month, income, expenses, net }]
export default function SummaryCards({ rows }) {
  const income = sumCents(rows.map((r) => r.income));
  const expenses = sumCents(rows.map((r) => r.expenses));
  const net = income - expenses;

  return (
    <div className="stat-grid">
      <Stat label="Income" value={formatCents(income)} tone="income" />
      <Stat label="Expenses" value={formatCents(expenses)} tone="expense" />
      <Stat label="Net" value={formatCents(net, true)} tone={net >= 0 ? "income" : "expense"} />
    </div>
  );
}
