import { humanize } from "../lib/api";

export function StatusPill({ value }: { value: string }) {
  const tone = ["available", "active", "completed", "verified", "resolved", "compliant", "sent"].includes(value)
    ? "success"
    : ["cancelled", "damaged", "rejected", "suspended", "closed"].includes(value)
      ? "danger"
      : ["pending", "payment_pending", "under_review", "open", "review", "expiry_alert"].includes(value)
        ? "warning"
        : "info";
  return <span className={`status status-${tone}`}>{humanize(value)}</span>;
}
