// Display helpers. The API sends money as strings like "12.50".
// Totals are added up in whole cents (integers) so floating point can't drift.

const pad = (n) => String(n).padStart(2, "0");
const TWO_DECIMALS = { minimumFractionDigits: 2, maximumFractionDigits: 2 };

export function formatMoney(value, type) {
  const formatted = Number(value).toLocaleString("en-US", TWO_DECIMALS);
  if (type === "expense") return `-${formatted}`;
  if (type === "income") return `+${formatted}`;
  return formatted;
}

export function formatPlain(number) {
  return Number(number).toLocaleString("en-US", TWO_DECIMALS);
}

// 1200 -> "1.2K" (for chart axis labels)
export function formatCompact(number) {
  return new Intl.NumberFormat("en-US", { notation: "compact" }).format(number);
}

// ---- money in cents ----
export const toCents = (value) => Math.round(parseFloat(value) * 100);
export const sumCents = (values) => values.reduce((total, v) => total + toCents(v), 0);

export function formatCents(cents, signed = false) {
  const text = (Math.abs(cents) / 100).toLocaleString("en-US", TWO_DECIMALS);
  if (cents < 0) return `-${text}`;
  return signed && cents > 0 ? `+${text}` : text;
}

// ---- dates ----
export const isoDate = (d) => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;

// Today's date as YYYY-MM-DD in the user's own time zone.
export const todayLocal = () => isoDate(new Date());

// First day of the month, n months ago (0 = this month).
export function monthsAgoStart(n) {
  const now = new Date();
  return isoDate(new Date(now.getFullYear(), now.getMonth() - n, 1));
}

export const yearStart = () => `${new Date().getFullYear()}-01-01`;

// "2026-03" -> "Mar 26"
export function monthLabel(yearMonth) {
  const [year, month] = yearMonth.split("-").map(Number);
  return new Date(Date.UTC(year, month - 1, 1)).toLocaleDateString("en-US", {
    month: "short",
    year: "2-digit",
    timeZone: "UTC",
  });
}
