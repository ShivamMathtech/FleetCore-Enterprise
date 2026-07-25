import { StatusPill } from "./StatusPill";

export type Column<T> = {
  key: keyof T | string;
  label: string;
  render?: (row: T) => React.ReactNode;
};

export function DataTable<T extends Record<string, unknown>>({ columns, rows, empty = "No records found" }: { columns: Column<T>[]; rows: T[]; empty?: string }) {
  if (!rows.length) return <div className="empty-state"><div className="empty-icon">◎</div><h3>{empty}</h3><p>Create or seed a record to see it here.</p></div>;
  return (
    <div className="table-wrap">
      <table>
        <thead><tr>{columns.map((column) => <th key={String(column.key)}>{column.label}</th>)}</tr></thead>
        <tbody>
          {rows.map((row, rowIndex) => (
            <tr key={(row.id as string | number | undefined) ?? rowIndex}>
              {columns.map((column) => {
                const value = row[column.key as keyof T];
                return <td key={String(column.key)}>{column.render ? column.render(row) : column.key === "status" && typeof value === "string" ? <StatusPill value={value} /> : String(value ?? "—")}</td>;
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
