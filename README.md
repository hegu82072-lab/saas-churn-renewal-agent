# SaaS 客户流失预警与续费建议 Agent 系统

这是一个面向 SaaS 企业客户成功团队的客户流失预警与续费建议 Agent 系统。系统整合客户使用数据、工单记录、合同信息、满意度反馈与付款情况，通过多 Agent 协作完成客户健康度评分、流失风险判断、风险原因归因、续费动作建议、客户经理跟进话术生成和风险客户排序。

该版本不是单页 Demo，而是包含后端 API、数据库、Agent 编排、前端看板、模拟数据和文档的完整工程结构。

---

## 1. 核心能力

- 客户健康度评分
- 流失风险等级判断
- 使用行为异常识别
- 工单与满意度风险识别
- 合同临期与价格敏感风险识别
- 风险原因归因
- 续费动作建议生成
- 客户经理沟通话术生成
- 高风险客户排序
- Agent 分析轨迹查看
- REST API 服务
- React 前端看板
- SQLite 本地数据库
- 模拟 SaaS 客户数据自动初始化

---

## 2. 多 Agent 流程

```text
客户数据
  │
  ├─ 客户画像 Agent
  │    汇总套餐、MRR、席位、行业、合同状态、满意度等信息
  │
  ├─ 使用行为分析 Agent
  │    识别登录下降、核心功能使用下降、席位启用率低、关键用户不活跃
  │
  ├─ 工单服务分析 Agent
  │    识别工单增多、严重工单、满意度下降、NPS 为负等服务风险
  │
  ├─ 合同商业分析 Agent
  │    识别合同临期、付款延迟、价格敏感、长期未 QBR
  │
  ├─ 流失风险判断 Agent
  │    综合多维信号计算风险分、健康度和风险等级
  │
  ├─ 风险归因 Agent
  │    输出主要风险来源、证据链和解释
  │
  ├─ 续费策略 Agent
  │    生成培训、服务补救、优惠、QBR、续费推进动作
  │
  └─ 话术生成 Agent
       生成客户经理可直接使用的跟进话术
```

---

## 3. 项目结构

```text
saas_churn_renewal_agent_full/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── agents/
│   │   ├── services/
│   │   ├── routers/
│   │   └── utils/
│   ├── tests/
│   └── requirements.txt
│
├── frontend/
│   ├── package.json
│   ├── vite.config.js
│   ├── index.html
│   └── src/
│
├── data/
│   ├── sample_customers.csv
│   ├── sample_usage_metrics.csv
│   ├── sample_support_summary.csv
│   └── sample_contracts.csv
│
├── docs/
│   ├── system_architecture.md
│   ├── agent_flow.md
│   └── api_design.md
│
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## 4. 本地运行

### 4.1 启动后端

```bash
cd backend
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

后端启动后访问：

```text
http://127.0.0.1:8000/docs
```

首次启动会自动创建 SQLite 数据库，并写入模拟客户数据。

### 4.2 启动前端

```bash
cd frontend
npm install
npm run dev
```

前端默认访问：

```text
http://127.0.0.1:5173
```

---

## 5. Docker 运行

```bash
docker compose up --build
```

- 后端：http://127.0.0.1:8000
- 前端：http://127.0.0.1:5173

---

## 6. 主要 API

```text
GET  /health
GET  /api/customers
GET  /api/customers/{customer_id}
POST /api/risk/analyze
POST /api/risk/analyze/{customer_id}
GET  /api/risk/ranking
GET  /api/renewal/{customer_id}
GET  /api/dashboard/summary
GET  /api/agent-trace/{customer_id}
```

---

## 7. 项目展示文案

我构建了一个面向 SaaS 企业客户成功团队的客户流失预警与续费建议 Agent 系统。系统通过多 Agent 协作整合产品使用数据、工单记录、合同信息和满意度反馈，自动完成客户健康度评分、流失风险判断、风险原因归因、续费策略生成和客户经理沟通话术推荐。项目不是简单规则打分工具，而是围绕客户续费管理场景设计的长链路智能决策系统，能够帮助企业更早发现高风险客户、解释风险来源，并给出可执行的续费跟进动作。
