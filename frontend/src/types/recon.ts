export type MatchStatus = "MATCHED" | "PARTIAL_MATCH" | "EXCEPTION" | "DUPLICATE" | "MISSING_RECORD";
export type ExceptionSeverity = "LOW" | "MEDIUM" | "HIGH" | "CRITICAL";
export type ExceptionCategory = 
  | "MISSING_INVOICE"
  | "MISSING_LEDGER"
  | "AMOUNT_MISMATCH"
  | "DATE_MISMATCH"
  | "DUPLICATE_TRANSACTION"
  | "UNKNOWN_VENDOR"
  | "UNMATCHED_CANDIDATE";

export type MatchingStage = 
  | "STAGE_1_NORMALIZATION"
  | "STAGE_2_DETERMINISTIC"
  | "STAGE_3_FUZZY"
  | "STAGE_4_SEMANTIC"
  | "STAGE_5_LLM_REASONING"
  | "HUMAN_OVERRIDE";

export interface BankTransaction {
  transaction_id: string;
  transaction_date: string;
  amount: number;
  currency: string;
  description: string;
  vendor_name: string;
  reference_number?: string | null;
  payment_method: string;
  account_id: string;
}

export interface Invoice {
  invoice_id: string;
  invoice_date: string;
  due_date?: string | null;
  vendor_name: string;
  amount: number;
  currency: string;
  purchase_order?: string | null;
  description: string;
  tax_amount: number;
  status: string;
}

export interface LedgerEntry {
  ledger_id: string;
  posting_date: string;
  account: string;
  vendor_name: string;
  amount: number;
  reference?: string | null;
  description: string;
  debit_credit: string;
  category: string;
}

export interface EvidenceItem {
  name: string;
  passed: boolean;
  score: number;
  detail: string;
  impact: "POSITIVE" | "NEUTRAL" | "NEGATIVE";
}

export interface EvidenceBreakdown {
  vendor_similarity: number;
  amount_similarity: number;
  date_similarity: number;
  reference_similarity: number;
  description_similarity: number;
  semantic_similarity: number;
  amount_difference: number;
  days_difference: number;
  items: EvidenceItem[];
}

export interface ReconciliationResult {
  match_id: string;
  transaction_id: string;
  invoice_id?: string | null;
  ledger_id?: string | null;
  status: MatchStatus;
  confidence_score: number;
  matching_stage: MatchingStage;
  evidence: EvidenceBreakdown;
  ai_reason: string;
  ai_recommendation: string;
  severity?: ExceptionSeverity | null;
  exception_category?: ExceptionCategory | null;
  is_resolved: boolean;
  resolved_by?: string | null;
  resolved_at?: string | null;
  resolution_notes?: string | null;
  ground_truth_invoice_id?: string | null;
  ground_truth_status?: string | null;
  is_correct_match?: boolean | null;
  bank_transaction?: BankTransaction;
  matched_invoice?: Invoice;
  matched_ledger?: LedgerEntry;
}

export interface ReconciliationSummary {
  total_records: number;
  matched_count: number;
  partial_match_count: number;
  exception_count: number;
  duplicate_count: number;
  missing_count: number;
  match_rate: number;
  auto_match_rate: number;
  exception_rate: number;
  average_confidence: number;
  processing_time_seconds: number;
  records_per_second: number;
  total_transaction_value: number;
  total_reconciled_value: number;
  total_unresolved_value: number;
  status_counts: Record<string, number>;
  severity_counts: Record<string, number>;
  category_counts: Record<string, number>;
  top_vendors_by_discrepancy: Array<{ vendor: string; count: number; amount: number }>;
}

export interface EvaluationMetrics {
  total_records: number;
  true_positives: number;
  false_positives: number;
  false_negatives: number;
  true_negatives: number;
  precision: number;
  recall: number;
  f1_score: number;
  accuracy: number;
  match_rate: number;
  auto_match_rate: number;
  exception_rate: number;
  average_confidence: number;
  processing_time_seconds: number;
  throughput_records_per_sec: number;
  total_transaction_value: number;
  total_reconciled_value: number;
  total_unresolved_value: number;
  error_breakdown?: Record<string, number>;
  stage_breakdown?: Record<string, number>;
}

export interface AuditLog {
  id: number;
  timestamp: string;
  transaction_id: string;
  invoice_id?: string | null;
  action_type: string;
  actor: string;
  matching_method: string;
  confidence: number;
  decision: string;
  reason: string;
  previous_status?: string | null;
  new_status: string;
}

export interface ReconciliationSettings {
  auto_match_threshold: number;
  partial_match_threshold: number;
  amount_tolerance_percent: number;
  amount_tolerance_abs: number;
  date_tolerance_days: number;
  enable_llm_reasoning: boolean;
  vendor_weight: number;
  amount_weight: number;
  date_weight: number;
  reference_weight: number;
  description_weight: number;
}

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  timestamp: string;
  referenced_transactions?: string[];
  calculated_data?: any;
}
