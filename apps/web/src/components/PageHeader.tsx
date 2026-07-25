export function PageHeader({ title, subtitle, action }: { title: string; subtitle: string; action?: React.ReactNode }) {
  return (
    <div className="page-header">
      <div><p className="eyebrow">FleetCore Enterprise</p><h1>{title}</h1><p>{subtitle}</p></div>
      {action && <div>{action}</div>}
    </div>
  );
}
