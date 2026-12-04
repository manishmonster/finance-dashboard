// Display helpers. The API sends money as strings like "12.50"; Number() is fine
// for showing a value, but never use floating point for money calculations.
export function formatMoney(value, type) {
  const formatted = Number(value).toLocaleString("en-US", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
  if (type === "expense") return `-${formatted}`;
  if (type === "income") return `+${formatted}`;
  return formatted;
}

// Today's date as YYYY-MM-DD in the user's own time zone.
export function todayLocal() {
  const d = new Date();
  const pad = (n) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
}
