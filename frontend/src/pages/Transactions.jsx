import { useEffect, useMemo, useState } from "react";
import { api } from "../api.js";
import TransactionForm from "../components/TransactionForm.jsx";
import { formatMoney } from "../format.js";

const PAGE_SIZE = 20;
const EMPTY_FILTERS = { account_id: "", category_id: "", date_from: "", date_to: "" };

export default function Transactions() {
  const [accounts, setAccounts] = useState([]);
  const [categories, setCategories] = useState([]);
  const [filters, setFilters] = useState(EMPTY_FILTERS);
  const [offset, setOffset] = useState(0);
  const [refreshKey, setRefreshKey] = useState(0); // bump to force a reload
  const [page, setPage] = useState({ items: [], total: 0 });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    Promise.all([api("/accounts"), api("/categories")])
      .then(([accountList, categoryList]) => {
        setAccounts(accountList);
        setCategories(categoryList);
      })
      .catch((err) => setError(err.message));
  }, []);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    api("/transactions", { params: { ...filters, limit: PAGE_SIZE, offset } })
      .then((data) => {
        if (!cancelled) {
          setPage(data);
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
  }, [filters, offset, refreshKey]);

  const accountName = useMemo(() => Object.fromEntries(accounts.map((a) => [a.id, a.name])), [accounts]);
  const categoryById = useMemo(() => Object.fromEntries(categories.map((c) => [c.id, c])), [categories]);

  function updateFilter(name, value) {
    setFilters({ ...filters, [name]: value });
    setOffset(0);
  }

  function clearFilters() {
    setFilters(EMPTY_FILTERS);
    setOffset(0);
  }

  function reload() {
    setRefreshKey((key) => key + 1);
  }

  function handleCreated() {
    setOffset(0); // new transactions show up at the top
    reload();
  }

  async function handleDelete(transaction) {
    if (!window.confirm("Delete this transaction?")) return;
    try {
      await api(`/transactions/${transaction.id}`, { method: "DELETE" });
      // If that was the last row on this page, step back one page.
      if (page.items.length === 1 && offset > 0) {
        setOffset(offset - PAGE_SIZE);
      } else {
        reload();
      }
    } catch (err) {
      setError(err.message);
    }
  }

  const from = page.total === 0 ? 0 : offset + 1;
  const to = Math.min(offset + PAGE_SIZE, page.total);

  return (
    <>
      <TransactionForm accounts={accounts} categories={categories} onCreated={handleCreated} />

      <h2>Transactions</h2>

      <section className="card filters">
        <label>
          Account
          <select value={filters.account_id} onChange={(e) => updateFilter("account_id", e.target.value)}>
            <option value="">All</option>
            {accounts.map((a) => (
              <option key={a.id} value={a.id}>
                {a.name}
              </option>
            ))}
          </select>
        </label>
        <label>
          Category
          <select value={filters.category_id} onChange={(e) => updateFilter("category_id", e.target.value)}>
            <option value="">All</option>
            {categories.map((c) => (
              <option key={c.id} value={c.id}>
                {c.name} ({c.type})
              </option>
            ))}
          </select>
        </label>
        <label>
          From
          <input type="date" value={filters.date_from} onChange={(e) => updateFilter("date_from", e.target.value)} />
        </label>
        <label>
          To
          <input type="date" value={filters.date_to} onChange={(e) => updateFilter("date_to", e.target.value)} />
        </label>
        <button type="button" onClick={clearFilters}>
          Clear filters
        </button>
      </section>

      {error && (
        <p className="alert" role="alert">
          {error}
        </p>
      )}

      <section className="card">
        {page.items.length === 0 ? (
          <p className="muted">{loading ? "Loading…" : "No transactions found."}</p>
        ) : (
          <div className={`table-wrap ${loading ? "loading" : ""}`}>
            <table>
              <thead>
                <tr>
                  <th>Date</th>
                  <th>Account</th>
                  <th>Category</th>
                  <th>Note</th>
                  <th className="amount">Amount</th>
                  <th></th>
                </tr>
              </thead>
              <tbody>
                {page.items.map((t) => {
                  const category = categoryById[t.category_id];
                  return (
                    <tr key={t.id}>
                      <td>{t.date}</td>
                      <td>{accountName[t.account_id] ?? "—"}</td>
                      <td>{category?.name ?? "—"}</td>
                      <td className="note">{t.note ?? ""}</td>
                      <td className={`amount ${category?.type ?? ""}`}>{formatMoney(t.amount, category?.type)}</td>
                      <td>
                        <button className="danger" onClick={() => handleDelete(t)}>
                          Delete
                        </button>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}

        <div className="pagination">
          <span className="muted">
            Showing {from}–{to} of {page.total}
          </span>
          <div className="buttons">
            <button disabled={offset === 0 || loading} onClick={() => setOffset(Math.max(0, offset - PAGE_SIZE))}>
              Previous
            </button>
            <button disabled={offset + PAGE_SIZE >= page.total || loading} onClick={() => setOffset(offset + PAGE_SIZE)}>
              Next
            </button>
          </div>
        </div>
      </section>
    </>
  );
}
