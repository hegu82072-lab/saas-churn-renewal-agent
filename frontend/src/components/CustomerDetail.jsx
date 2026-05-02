import RiskBadge from "./RiskBadge.jsx";

export default function CustomerDetail({ analysis, renewal, trace }) {
  if (!analysis) {
    return (
      <div className="panel empty">
        请选择一个客户查看 Agent 分析详情。
      </div>
    );
  }

  return (
    <div className="detail-grid">
      <div className="panel">
        <div className="panel-header">
          <div>
            <h2>{analysis.company_name}</h2>
            <p>{analysis.customer_id} · {analysis.industry} · {analysis.plan}</p>
          </div>
          <RiskBadge level={analysis.risk_level} />
        </div>

        <div className="score-grid">
          <div>
            <span>健康度</span>
            <strong>{analysis.health_score}</strong>
          </div>
          <div>
            <span>风险分</span>
            <strong>{analysis.risk_score}</strong>
          </div>
          <div>
            <span>优先级</span>
            <strong>{analysis.priority_score}</strong>
          </div>
          <div>
            <span>MRR</span>
            <strong>¥{analysis.mrr.toLocaleString()}</strong>
          </div>
        </div>

        <h3>风险解释</h3>
        <p className="explanation">{analysis.explanation}</p>

        <h3>异常信号</h3>
        <div className="signal-list">
          {analysis.signals?.length ? analysis.signals.map((signal, index) => (
            <div className="signal-item" key={`${signal.name}-${index}`}>
              <div>
                <b>{signal.name}</b>
                <span>{signal.category}</span>
              </div>
              <p>{signal.evidence}</p>
            </div>
          )) : <p>暂无明显异常信号。</p>}
        </div>
      </div>

      <div className="panel">
        <h3>续费动作建议</h3>
        <ol className="actions">
          {(renewal?.recommended_actions || analysis.recommended_actions || []).map((item, index) => (
            <li key={index}>{item}</li>
          ))}
        </ol>

        <h3>客户经理跟进话术</h3>
        <div className="script-box">{renewal?.manager_script || analysis.manager_script}</div>

        <h3>续费邮件草稿</h3>
        <pre className="email-box">{renewal?.email_draft || "暂无邮件草稿"}</pre>
      </div>

      <div className="panel wide">
        <h3>Agent 分析轨迹</h3>
        <pre className="trace-box">{JSON.stringify(trace?.latest_trace || analysis.agent_trace || {}, null, 2)}</pre>
      </div>
    </div>
  );
}
