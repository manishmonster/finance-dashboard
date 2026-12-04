import { useEffect, useState } from "react";
import { api } from "../api.js";
import CategoryChart from "../components/CategoryChart.jsx";
import MonthlyChart from "../components/MonthlyChart.jsx";
import SummaryCards from "../components/SummaryCards.jsx";
import { monthsAgoStart, todayLocal, yearStart } from "../format.js";

const ALL_TIME = { date_from: "", date_to: "" };

const PRESETS = [
  { label: "Last 3 months", range: () => ({ date_from: monthsAgoStart(2), date_to: todayLocal() }) },
  { label: "Last 6 months", range: () => ({ date_from: monthsAgoStart(5), date_to: todayLocal() }) },
  { label: "This year", range: () => ({ date_from: yearStart(), date_to: todayLocal() }) },
  { label: "All time", range: () => ALL_TIME },
];

export default function Dashboard() {
  const [range, setRange] = useState(ALL_TIME);
  const [monthly, setMonthly] = useState([]);
  const [categoryReport, setCategoryReport] = useState({ total: "0", rows: [] });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  // Runs on the first render and again whenever the date range changes.
  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    Promise.all([
      api("/reports/monthly-summary", { params: range }),
      api("/reports/by-category", { params: { ...range, type: "expense" } }),
    ])
      .then(([monthlyData, categoryData]) => {
        if (!cancelled) {
          setMonthly(monthlyData);
          setCategoryReport(categoryData);
          setError("");
        }
      })
      .catch((err) => {
        if (!cancelled) setError(err.message);
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, [range]);

  const empty = (message) => <p className="muted">{loading ? "Loading…" : message}</p>;

  return (
    <>
      <h2>Dashboard</h2>

      <section className="card range-bar">
        <div className="dates">
          <label>
            From
            <input type="date" value={range.date_from} onChange={(e) => setRange({ ...range, date_from: e.target.value })} />
          </label>
          <label>
            To
            <input type="date" value={range.date_to} onChange={(e) => setRange({ ...range, date_to: e.target.value })} />
          </label>
        </div>
        <div className="presets">
          {PRESETS.map((preset) => (
            <button key={preset.label} type="button" onClick={() => setRange(preset.range())}>
              {preset.label}
            </button>
          ))}
        </div>
      </section>

      {error && (
        <p className="alert" role="alert">
          {error}
        </p>
      )}

      <div className={loading ? "dim" : ""}>
        <SummaryCards rows={monthly} />

        <section className="card">
          <h3>Income vs expenses by month</h3>
          {monthly.length === 0 ? empty("No data in this period.") : <MonthlyChart rows={monthly} />}
        </section>

        <section className="card">
          <h3>Spending by category</h3>
          {categoryReport.rows.length === 0 ? empty("No expenses in this period.") : <CategoryChart rows={categoryReport.rows} />}
        </section>
      </div>
    </>
  );
}
