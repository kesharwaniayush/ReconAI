from typing import List, Optional, Dict, Any, Union
from pydantic import BaseModel, Field
from datetime import datetime, date
from enum import Enum

class MatchStatus(str, Enum):
    MATCHED = 'MATCHED'
    PARTIAL_MATCH = 'PARTIAL_MATCH'
    EXCEPTION = 'EXCEPTION'
    DUPLICATE = 'DUPLICATE'
    MISSING_RECORD = 'MISSING_RECORD'

class ExceptionSeverity(str, Enum):
    LOW = 'LOW'
    MEDIUM = 'MEDIUM'
    HIGH = 'HIGH'
    CRITICAL = 'CRITICAL'

class ExceptionCategory(str, Enum):
    MISSING_INVOICE = 'MISSING_INVOICE'
    MISSING_LEDGER = 'MISSING_LEDGER'
    AMOUNT_MISMATCH = 'AMOUNT_MISMATCH'
    DATE_MISMATCH = 'DATE_MISMATCH'
    DUPLICATE_TRANSACTION = 'DUPLICATE_TRANSACTION'
    UNKNOWN_VENDOR = 'UNKNOWN_VENDOR'
    UNMATCHED_CANDIDATE = 'UNMATCHED_CANDIDATE'

class MatchingStage(str, Enum):
    STAGE_1_NORMALIZATION = 'STAGE_1_NORMALIZATION'
    STAGE_2_DETERMINISTIC = 'STAGE_2_DETERMINISTIC'
    STAGE_3_FUZZY = 'STAGE_3_FUZZY'
    STAGE_4_SEMANTIC = 'STAGE_4_SEMANTIC'
    STAGE_5_LLM_REASONING = 'STAGE_5_LLM_REASONING'
    HUMAN_OVERRIDE = 'HUMAN_OVERRIDE'

class BankTransactionSchema(BaseModel):
    transaction_id: str
    transaction_date: str
    amount: float
    currency: str = 'INR'
    description: str
    vendor_name: str
    reference_number: Optional[str] = None
    payment_method: str = 'NEFT'
    account_id: str = 'ACC-001'
    raw_data: Optional[Dict[str, Any]] = None

class InvoiceSchema(BaseModel):
    invoice_id: str
    invoice_date: str
    due_date: Optional[str] = None
    vendor_name: str
    amount: float
    currency: str = 'INR'
    purchase_order: Optional[str] = None
    description: str
    tax_amount: float = 0.0
    status: str = 'ISSUED'

class LedgerEntrySchema(BaseModel):
    ledger_id: str
    posting_date: str
    account: str
    vendor_name: str
    amount: float
    reference: Optional[str] = None
    description: str
    debit_credit: str = 'DEBIT'
    category: str = 'Operational Expense'

class EvidenceItem(BaseModel):
    name: str
    passed: bool
    score: float
    detail: str
    impact: str = 'POSITIVE'

class EvidenceBreakdown(BaseModel):
    vendor_similarity: float = 0.0
    amount_similarity: float = 0.0
    date_similarity: float = 0.0
    reference_similarity: float = 0.0
    description_similarity: float = 0.0
    semantic_similarity: float = 0.0
    amount_difference: float = 0.0
    days_difference: int = 0
    items: List[EvidenceItem] = []

class ReconciliationResultSchema(BaseModel):
    match_id: str
    transaction_id: str
    invoice_id: Optional[str] = None
    ledger_id: Optional[str] = None
    status: MatchStatus
    confidence_score: float
    matching_stage: MatchingStage
    evidence: EvidenceBreakdown
    ai_reason: str
    ai_recommendation: str
    severity: Optional[ExceptionSeverity] = None
    exception_category: Optional[ExceptionCategory] = None
    is_resolved: bool = False
    resolved_by: Optional[str] = None
    resolved_at: Optional[str] = None
    resolution_notes: Optional[str] = None
    ground_truth_invoice_id: Optional[str] = None
    ground_truth_ledger_id: Optional[str] = None
    ground_truth_status: Optional[str] = None
    is_correct_match: Optional[bool] = None
    bank_transaction: Optional[BankTransactionSchema] = None
    matched_invoice: Optional[InvoiceSchema] = None
    matched_ledger: Optional[LedgerEntrySchema] = None

class AuditLogSchema(BaseModel):
    id: int
    timestamp: str
    transaction_id: str
    invoice_id: Optional[str] = None
    action_type: str
    actor: str
    matching_method: str
    confidence: float
    decision: str
    reason: str
    previous_status: Optional[str] = None
    new_status: str

class ReconciliationSettingsSchema(BaseModel):
    auto_match_threshold: float = 90.0
    partial_match_threshold: float = 75.0
    amount_tolerance_percent: float = 1.0
    amount_tolerance_abs: float = 100.0
    date_tolerance_days: int = 5
    enable_llm_reasoning: bool = True
    vendor_weight: float = 0.35
    amount_weight: float = 0.30
    date_weight: float = 0.15
    reference_weight: float = 0.10
    description_weight: float = 0.10

class ExceptionResolutionRequest(BaseModel):
    action: str
    invoice_id: Optional[str] = None
    ledger_id: Optional[str] = None
    notes: Optional[str] = 'Manual resolution by financial controller'
    reviewer_name: str = 'Finance Controller'

class ChatMessage(BaseModel):
    role: str
    content: str
    timestamp: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

class ChatRequest(BaseModel):
    query: str
    conversation_history: List[ChatMessage] = []

class ChatResponse(BaseModel):
    answer: str
    referenced_transactions: List[str] = []
    calculated_data: Optional[Dict[str, Any]] = None
    sql_or_filter_used: Optional[str] = None

class ConfusionMatrix(BaseModel):
    true_positives: int
    false_positives: int
    false_negatives: int
    true_negatives: int

class EvaluationMetricsSchema(BaseModel):
    total_records: int
    true_positives: int
    false_positives: int
    false_negatives: int
    true_negatives: int
    precision: float
    recall: float
    f1_score: float
    accuracy: float
    match_rate: float
    auto_match_rate: float
    exception_rate: float
    average_confidence: float
    processing_time_seconds: float
    throughput_records_per_sec: float
    total_transaction_value: float
    total_reconciled_value: float
    total_unresolved_value: float
    error_breakdown: Dict[str, int] = {}
    stage_breakdown: Dict[str, int] = {}

class ReconciliationSummarySchema(BaseModel):
    total_records: int
    matched_count: int
    partial_match_count: int
    exception_count: int
    duplicate_count: int
    missing_count: int
    match_rate: float
    auto_match_rate: float
    exception_rate: float
    average_confidence: float
    processing_time_seconds: float
    records_per_second: float
    total_transaction_value: float
    total_reconciled_value: float
    total_unresolved_value: float
    status_counts: Dict[str, int]
    severity_counts: Dict[str, int]
    category_counts: Dict[str, int]
    top_vendors_by_discrepancy: List[Dict[str, Any]] = []

class GenerateDataRequest(BaseModel):
    record_count: int = 100
    seed: int = 42
    auto_run_reconciliation: bool = True
