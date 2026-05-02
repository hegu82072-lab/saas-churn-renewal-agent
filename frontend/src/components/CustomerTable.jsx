import RiskBadge from "./RiskBadge.jsx";

export default function CustomerTable({ rows, selectedId, onSelect }) {
  return (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>
            <th>客户</th>
            <th>行业</th>
            <th>套餐</th>
            <th>MRR</th>
            <th>到期天数</th>
            <th>健康度</th>
            <th>风险分</th>
            <th>等级</th>
            <th>主要原因</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr
              key={row.customer_id}
              className={selectedId === row.customer_id ? "selected-row" : ""}
              onClick={() => onSelect(row.customer_id)}
            >
              <td>
                <div className="customer-name">{row.company_name}</div>
                <div className="customer-id">{row.customer_id}</div>
              </td>
              <td>{row.industry}</td>
              <td>{row.plan}</td>
              <td>¥{row.mrr.toLocaleString()}</td>
              <td>{row.contract_days_left}</td>
              <td>{row.health_score}</td>
              <td>{row.risk_score}</td>
              <td><RiskBadge level={row.risk_level} /></td>
              <td>{row.main_reasons?.join("、") || "暂无明显风险"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
