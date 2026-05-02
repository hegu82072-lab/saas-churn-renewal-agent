const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: {
      "Content-Type": "application/json"
    },
    ...options
  });

  if (!response.ok) {
    const text = await response.text();
    throw new Error(text || `HTTP ${response.status}`);
  }

  return response.json();
}

export const api = {
  health: () => request("/health"),
  customers: () => request("/api/customers?limit=500"),
  customerDetail: (customerId) => request(`/api/customers/${customerId}`),
  summary: () => request("/api/dashboard/summary"),
  ranking: (limit = 100) => request(`/api/risk/ranking?limit=${limit}`),
  analyzeAll: () => request("/api/risk/analyze", { method: "POST" }),
  analyzeCustomer: (customerId) => request(`/api/risk/analyze/${customerId}`, { method: "POST" }),
  renewal: (customerId) => request(`/api/renewal/${customerId}`),
  trace: (customerId) => request(`/api/agent-trace/${customerId}`)
};
