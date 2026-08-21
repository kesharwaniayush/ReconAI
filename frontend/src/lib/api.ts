import type {
  ReconciliationSummary,
  ReconciliationResult,
  EvaluationMetrics,
  AuditLog,
  ReconciliationSettings
} from "../types/recon";

const API_BASE = import.meta.env.VITE_API_BASE || "http://localhost:8000/api";

export async function fetchSummary(): Promise<ReconciliationSummary> {
  const res = await fetch(`${API_BASE}/reconciliation/summary`);
  if (!res.ok) throw new Error("Failed to fetch summary KPIs");
  return res.json();
}

export async function fetchResults(params: {
  search?: string;
  status?: string;
  vendor?: string;
  severity?: string;
  stage?: string;
  limit?: number;
  offset?: number;
}): Promise<{ total: number; items: ReconciliationResult[] }> {
  const query = new URLSearchParams();
  if (params.search) query.append("search", params.search);
  if (params.status) query.append("status", params.status);
  if (params.vendor) query.append("vendor", params.vendor);
  if (params.severity) query.append("severity", params.severity);
  if (params.stage) query.append("stage", params.stage);
  if (params.limit) query.append("limit", params.limit.toString());
  if (params.offset) query.append("offset", params.offset.toString());

  const res = await fetch(`${API_BASE}/reconciliation/results?${query.toString()}`);
  if (!res.ok) throw new Error("Failed to fetch reconciliation results");
  return res.json();
}

export async function fetchTransactionDetail(txnId: string): Promise<any> {
  const res = await fetch(`${API_BASE}/reconciliation/transaction/${txnId}`);
  if (!res.ok) throw new Error("Failed to fetch transaction detail");
  return res.json();
}

export async function fetchExceptions(severity?: string, category?: string): Promise<{ total: number; items: any[] }> {
  const query = new URLSearchParams();
  if (severity) query.append("severity", severity);
  if (category) query.append("category", category);

  const res = await fetch(`${API_BASE}/exceptions?${query.toString()}`);
  if (!res.ok) throw new Error("Failed to fetch exception queue");
  return res.json();
}

export async function resolveException(
  txnId: string,
  payload: { action: string; invoice_id?: string; notes?: string; reviewer_name?: string }
): Promise<any> {
  const res = await fetch(`${API_BASE}/exceptions/${txnId}/resolve`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  if (!res.ok) throw new Error("Failed to resolve exception");
  return res.json();
}

export async function fetchEvaluation(): Promise<EvaluationMetrics> {
  const res = await fetch(`${API_BASE}/evaluation`);
  if (!res.ok) throw new Error("Failed to fetch evaluation metrics");
  return res.json();
}

export async function fetchAuditLogs(limit: number = 100): Promise<AuditLog[]> {
  const res = await fetch(`${API_BASE}/audit?limit=${limit}`);
  if (!res.ok) throw new Error("Failed to fetch audit trail");
  return res.json();
}

export async function fetchSettings(): Promise<ReconciliationSettings> {
  const res = await fetch(`${API_BASE}/settings`);
  if (!res.ok) throw new Error("Failed to fetch settings");
  return res.json();
}

export async function updateSettings(settings: ReconciliationSettings): Promise<ReconciliationSettings> {
  const res = await fetch(`${API_BASE}/settings`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(settings)
  });
  if (!res.ok) throw new Error("Failed to update settings");
  return res.json();
}

export async function generateDemoData(recordCount: number = 100, seed: number = 42): Promise<any> {
  const res = await fetch(`${API_BASE}/data/generate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ record_count: recordCount, seed, auto_run_reconciliation: true })
  });
  if (!res.ok) throw new Error("Failed to generate demo dataset");
  return res.json();
}

export async function runReconciliation(): Promise<any> {
  const res = await fetch(`${API_BASE}/reconciliation/run`, {
    method: "POST"
  });
  if (!res.ok) throw new Error("Failed to run reconciliation pipeline");
  return res.json();
}

export async function uploadFinancialFiles(formData: FormData): Promise<any> {
  const res = await fetch(`${API_BASE}/data/upload`, {
    method: "POST",
    body: formData
  });
  if (!res.ok) throw new Error("Failed to upload financial files");
  return res.json();
}

export async function sendChatMessage(query: string, history: any[] = []): Promise<any> {
  const res = await fetch(`${API_BASE}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ query, conversation_history: history })
  });
  if (!res.ok) throw new Error("Failed to get chat response");
  return res.json();
}

export function formatCurrency(amount: number, currency: string = "INR"): string {
  if (amount === undefined || amount === null || isNaN(amount)) return "₹0.00";
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: currency,
    maximumFractionDigits: 2
  }).format(amount);
}
