import { useState } from "react";
import { api } from "../api.js";
import { todayLocal } from "../format.js";

export default function TransactionForm({ accounts, categories, onCreated }) {
  const [accountId, setAccountId] = useState("");
  const [categoryId, setCategoryId] = useState("");
  const [amount, setAmount] = useState("");
  const [date, setDate] = useState(todayLocal());
  const [note, setNote] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  if (accounts.length === 0 || categories.length === 0) {
    return (
      <section className="card">
        <p className="muted">
          To add transactions you need at least one account and one category. Create them in the API docs
          (http://localhost:8000/docs), or log in as the demo user after running the seed script.
        </p>
      </section>
    );
  }

  // Until the user picks something, default to the first option in each list.
  const selectedAccount = accountId || String(accounts[0].id);
  const selectedCategory = categoryId || String(categories[0].id);

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");
    setBusy(true);
    try {
      await api("/transactions", {
        method: "POST",
        body: {
          account_id: Number(selectedAccount),
          category_id: Number(selectedCategory),
          amount, // sent as text so decimals stay exact
          date,
          note: note.trim() || null,
        },
      });
      setAmount("");
      setNote("");
      onCreated();
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="card">
      <h2>Add transaction</h2>
      {error && (
        <p className="alert" role="alert">
          {error}
        </p>
      )}
      <form className="form-grid" onSubmit={handleSubmit}>
        <label>
          Account
          <select value={selectedAccount} onChange={(e) => setAccountId(e.target.value)}>
            {accounts.map((a) => (
              <option key={a.id} value={a.id}>
                {a.name}
              </option>
            ))}
          </select>
        </label>
        <label>
          Category
          <select value={selectedCategory} onChange={(e) => setCategoryId(e.target.value)}>
            {["expense", "income"].map((type) => (
              <optgroup key={type} label={type === "expense" ? "Expenses" : "Income"}>
                {categories
                  .filter((c) => c.type === type)
                  .map((c) => (
                    <option key={c.id} value={c.id}>
                      {c.name}
                    </option>
                  ))}
              </optgroup>
            ))}
          </select>
        </label>
        <label>
          Amount
          <input
            type="number"
            min="0.01"
            step="0.01"
            value={amount}
            onChange={(e) => setAmount(e.target.value)}
            placeholder="0.00"
            required
          />
        </label>
        <label>
          Date
          <input type="date" value={date} onChange={(e) => setDate(e.target.value)} required />
        </label>
        <label>
          Note (optional)
          <input type="text" value={note} maxLength={255} onChange={(e) => setNote(e.target.value)} />
        </label>
        <button className="primary" type="submit" disabled={busy}>
          {busy ? "Adding…" : "Add"}
        </button>
      </form>
    </section>
  );
}
