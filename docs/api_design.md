# API 设计

## 健康检查

```http
GET /health
```

## 客户

```http
GET /api/customers
GET /api/customers/{customer_id}
```

## 风险分析

```http
POST /api/risk/analyze
POST /api/risk/analyze/{customer_id}
GET /api/risk/ranking
```

## 续费建议

```http
GET /api/renewal/{customer_id}
```

## 看板

```http
GET /api/dashboard/summary
```

## Agent 轨迹

```http
GET /api/agent-trace/{customer_id}
```
