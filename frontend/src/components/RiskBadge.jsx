export default function RiskBadge({ level }) {
  const cls =
    level === "高风险"
      ? "badge badge-high"
      : level === "中风险"
      ? "badge badge-medium"
      : "badge badge-low";

  return <span className={cls}>{level}</span>;
}
