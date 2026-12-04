import { useEffect, useState } from "react";
import { api } from "../api.js";
import CategoryChart from "../components/CategoryChart.jsx";
import MonthlyChart from "../components/MonthlyChart.jsx";
import SummaryCards from "../components/SummaryCards.jsx";

export default function Dashboard() {
  const [monthly, setMonthly] = useState([]);
  const [categoryReport, setCategoryReport] = useState({ total: "0", rows: [] });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    // Both reports are requested at the same time.
    Promise.all([api("/reports/monthly-summary"), api("/reports/by-category", { params: { type: "expense" } })])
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
  }, []);

  const empty = (message) => <p className="muted">{loading ? "Loading…" : message}</p>;

  return (
    <>
      <h2>Dashboard</h2>

      {error && (
        <p className="alert" role="alert">
          {error}
        </p>
      )}

      <div className={loading ? "dim" : ""}>
        <SummaryCards rows={monthly} />

        <section className="card">
          <h3>Income vs expenses by month</h3>
          {monthly.length === 0 ? empty("No data yet. Add some transactions first.") : <MonthlyChart rows={monthly} />}
        </section>

        <section className="card">
          <h3>Spending by category</h3>
          {categoryReport.rows.length === 0 ? empty("No expenses yet.") : <CategoryChart rows={categoryReport.rows} />}
        </section>
      </div>
    </>
  );
}
