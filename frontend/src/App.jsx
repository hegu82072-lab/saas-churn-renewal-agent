import { useEffect, useMemo, useState } from "react";
import { Activity, RefreshCw, Search, ShieldAlert } from "lucide-react";

import { api } from "./api.js";
import StatCard from "./components/StatCard.jsx";
import CustomerTable from "./components/CustomerTable.jsx";
import CustomerDetail from "./components/CustomerDetail.jsx";

export default function App() {
  const [summary, setSummary] = useState(null);
  const [ranking, setRanking] = useState([]);
  const [selectedId, setSelectedId] = useState(null);
  const [analysis, setAnalysis] = useState(null);
  const [renewal, setRenewal] = useState(null);
  const [trace, setTrace] = useState(null);
  const [keyword, setKeyword] = useState("");
  const [riskFilter, setRiskFilter] = useState("全部");
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");

  async function loadDashboard() {
    setLoading(true);
    setMessage("");
    try {
      const [summaryData, rankingData] = await Promise.all([
        api.summary(),
        api.ranking(200)
      ]);
      setSummary(summaryData);
      setRanking(rankingData);
      if (!selectedId && rankingData.length > 0) {
        setSelectedId(rankingData[0].customer_id);
      }
    } catch (err) {
      setMessage(`加载失败：${err.message}`);
    } finally {
      setLoading(false);
    }
  }

  async function loadCustomer(customerId) {
    if (!customerId) return;
    setLoading(true);
    setMessage("");
    try {
      const [analysisData, renewalData, traceData] = await Promise.all([
        api.analyzeCustomer(customerId),
        api.renewal(customerId),
        api.trace(customerId)
      ]);
      setAnalysis(analysisData);
      setRenewal(renewalData);
      setTrace(traceData);
    } catch (err) {
      setMessage(`客户分析失败：${err.message}`);
    } finally {
      setLoading(false);
    }
  }

  async function analyzeAll() {
    setLoading(true);
    setMessage("");
    try {
      await api.analyzeAll();
      await loadDashboard();
      setMessage("已完成全量客户风险分析。");
    } catch (err) {
      setMessage(`分析失败：${err.message}`);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadDashboard();
  }, []);

  useEffect(() => {
    loadCustomer(selectedId);
  }, [selectedId]);

  const filteredRanking = useMemo(() => {
    return ranking.filter((row) => {
      const matchRisk = riskFilter === "全部" || row.risk_level === riskFilter;
      const lower = keyword.trim().toLowerCase();
      const matchKeyword =
        !lower ||
        row.company_name.toLowerCase().includes(lower) ||
        row.customer_id.toLowerCase().includes(lower) ||
        row.industry.toLowerCase().includes(lower);
      return matchRisk && matchKeyword;
    });
  }, [ranking, keyword, riskFilter]);

  return (
    <div className="app">
      <header className="hero">
        <div>
          <div className="eyebrow"><ShieldAlert size={16} /> SaaS Customer Success Agent</div>
          <h1>SaaS 客户流失预警与续费建议 Agent 系统</h1>
          <p>
            整合使用数据、工单记录和合同信息，通过多 Agent 协作输出健康度、流失风险、风险归因、续费动作和客户经理话术。
          </p>
        </div>
        <button className="primary-btn" onClick={analyzeAll} disabled={loading}>
          <RefreshCw size={16} /> {loading ? "处理中..." : "全量重新分析"}
        </button>
      </header>

      {message && <div className="message">{message}</div>}

      <section className="stats">
        <StatCard title="客户总数" value={summary?.total_customers ?? "-"} />
        <StatCard title="高风险客户" value={summary?.high_risk_customers ?? "-"} hint="需立即跟进" />
        <StatCard title="中风险客户" value={summary?.medium_risk_customers ?? "-"} hint="建议本周处理" />
        <StatCard title="风险 MRR" value={summary ? `¥${summary.risk_mrr.toLocaleString()}` : "-"} />
        <StatCard title="平均健康度" value={summary?.average_health_score ?? "-"} />
      </section>

      <section className="workspace">
        <div className="panel ranking-panel">
          <div className="toolbar">
            <div className="search-box">
              <Search size={16} />
              <input
                value={keyword}
                onChange={(e) => setKeyword(e.target.value)}
                placeholder="搜索客户、ID 或行业"
              />
            </div>
            <select value={riskFilter} onChange={(e) => setRiskFilter(e.target.value)}>
              <option>全部</option>
              <option>高风险</option>
              <option>中风险</option>
              <option>低风险</option>
            </select>
          </div>

          <div className="section-title">
            <Activity size={18} />
            风险客户排序
          </div>

          <CustomerTable
            rows={filteredRanking}
            selectedId={selectedId}
            onSelect={setSelectedId}
          />
        </div>

        <CustomerDetail analysis={analysis} renewal={renewal} trace={trace} />
      </section>
    </div>
  );
}
