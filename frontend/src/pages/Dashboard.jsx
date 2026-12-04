import { useEffect, useState } from "react";
import { api } from "../api.js";
import MonthlyChart from "../components/MonthlyChart.jsx";
import SummaryCards from "../components/SummaryCards.jsx";

export default function Dashboard() {
  const [monthly, setMonthly] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let cancelled = false; // ignore stale answers, same idea as the transactions page
    setLoading(true);
    api("/reports/monthly-summary")
      .then((data) => {
        if (!cancelled) {
          setMonthly(data);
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
          {monthly.length === 0 ? (
            <p className="muted">{loading ? "Loading…" : "No data yet. Add some transactions first."}</p>
          ) : (
            <MonthlyChart rows={monthly} />
          )}
        </section>
      </div>
    </>
  );
}
