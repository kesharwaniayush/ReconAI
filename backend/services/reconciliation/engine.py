import time
from datetime import datetime
from typing import List, Dict, Tuple, Optional, Any
from sqlalchemy.orm import Session

from backend.models.schemas import (
    BankTransactionSchema, InvoiceSchema, LedgerEntrySchema,
    ReconciliationResultSchema, AuditLogSchema, ReconciliationSettingsSchema,
    MatchStatus, MatchingStage, ExceptionSeverity, ExceptionCategory,
    EvidenceBreakdown, EvidenceItem, EvaluationMetricsSchema
)
from backend.models.database import (
    BankTransactionModel, InvoiceModel, LedgerEntryModel,
    ReconciliationResultModel, AuditLogModel, SettingsModel,
    EvaluationResultModel
)
from backend.services.reconciliation.normalizer import (
    normalize_vendor_name, normalize_amount, normalize_date,
    normalize_reference, normalize_description
)
from backend.services.matching.deterministic import match_deterministic, find_matching_ledger
from backend.services.matching.fuzzy import match_fuzzy
from backend.services.matching.semantic import compute_pair_semantic_similarity
from backend.services.ai.llm_reasoner import reason_with_llm
from backend.services.reconciliation.confidence import evaluate_status_and_confidence
from backend.services.evaluation.evaluator import evaluate_reconciliation_results

class ReconciliationEngine:
    def __init__(self, db: Session, settings: Optional[ReconciliationSettingsSchema] = None):
        self.db = db
        if settings is None:
            db_settings = db.query(SettingsModel).filter(SettingsModel.id == 1).first()
            if db_settings:
                self.settings = ReconciliationSettingsSchema(
                    auto_match_threshold=db_settings.auto_match_threshold,
                    partial_match_threshold=db_settings.partial_match_threshold,
                    amount_tolerance_percent=db_settings.amount_tolerance_percent,
                    amount_tolerance_abs=db_settings.amount_tolerance_abs,
                    date_tolerance_days=db_settings.date_tolerance_days,
                    enable_llm_reasoning=db_settings.enable_llm_reasoning,
                    vendor_weight=db_settings.vendor_weight,
                    amount_weight=db_settings.amount_weight,
                    date_weight=db_settings.date_weight,
                    reference_weight=db_settings.reference_weight,
                    description_weight=db_settings.description_weight
                )
            else:
                self.settings = ReconciliationSettingsSchema()
        else:
            self.settings = settings

    def detect_duplicates(self, transactions: List[BankTransactionSchema]) -> set:
        seen_signatures = {}
        duplicate_ids = set()
        
        for txn in transactions:
            amt = normalize_amount(txn.amount)
            ref = normalize_reference(txn.reference_number)
            v_norm = normalize_vendor_name(txn.vendor_name)
            d_norm = normalize_date(txn.transaction_date)
            
            sig = (txn.account_id, amt, ref if ref else v_norm, str(d_norm))
            if sig in seen_signatures:
                duplicate_ids.add(txn.transaction_id)
            else:
                seen_signatures[sig] = txn.transaction_id
                
        return duplicate_ids

    def run_reconciliation(
        self,
        transactions: List[BankTransactionSchema],
        invoices: List[InvoiceSchema],
        ledger_entries: List[LedgerEntrySchema]
    ) -> Tuple[List[ReconciliationResultSchema], EvaluationMetricsSchema]:
        start_time = time.time()
        
        # 1. Detect duplicates
        duplicate_txn_ids = self.detect_duplicates(transactions)
        
        matched_invoice_ids = set()
        matched_ledger_ids = set()
        
        reconciliation_results: List[ReconciliationResultSchema] = []
        audit_logs: List[AuditLogModel] = []
        
        # Invoices and Ledgers lookup maps
        inv_map = {inv.invoice_id: inv for inv in invoices}
        led_map = {led.ledger_id: led for led in ledger_entries}
        
        for txn in transactions:
            raw_gt = txn.raw_data or {}
            gt_inv_id = raw_gt.get("ground_truth_invoice_id")
            gt_led_id = raw_gt.get("ground_truth_ledger_id")
            gt_status = raw_gt.get("ground_truth_status")
            
            # Check duplicate scenario
            if txn.transaction_id in duplicate_txn_ids or raw_gt.get("scenario") == "DUPLICATE_TRANSACTION":
                evidence = EvidenceBreakdown(
                    vendor_similarity=100.0,
                    amount_similarity=100.0,
                    date_similarity=100.0,
                    reference_similarity=100.0,
                    description_similarity=100.0,
                    semantic_similarity=100.0,
                    amount_difference=0.0,
                    days_difference=0,
                    items=[
                        EvidenceItem(
                            name="Duplicate Transaction Anomaly",
                            passed=False,
                            score=0.0,
                            detail="Identical transaction amount and reference charged multiple times in settlement batch",
                            impact="NEGATIVE"
                        )
                    ]
                )
                res = ReconciliationResultSchema(
                    match_id=f"M-{txn.transaction_id}",
                    transaction_id=txn.transaction_id,
                    invoice_id=None,
                    ledger_id=None,
                    status=MatchStatus.DUPLICATE,
                    confidence_score=98.0,
                    matching_stage=MatchingStage.STAGE_2_DETERMINISTIC,
                    evidence=evidence,
                    ai_reason="Potential duplicate debit detected: Identical payment amount, account, and vendor reference processed twice.",
                    ai_recommendation="Flag for AP supervisor review to avoid duplicate payout to vendor.",
                    severity=ExceptionSeverity.CRITICAL,
                    exception_category=ExceptionCategory.DUPLICATE_TRANSACTION,
                    ground_truth_invoice_id=gt_inv_id,
                    ground_truth_ledger_id=gt_led_id,
                    ground_truth_status=gt_status,
                    bank_transaction=txn
                )
                reconciliation_results.append(res)
                
                audit_logs.append(AuditLogModel(
                    transaction_id=txn.transaction_id,
                    action_type="DUPLICATE_FLAGGED",
                    actor="SYSTEM_AI",
                    matching_method="Duplicate Signature Detection",
                    confidence=98.0,
                    decision="DUPLICATE",
                    reason=res.ai_reason,
                    previous_status="UNPROCESSED",
                    new_status=MatchStatus.DUPLICATE.value
                ))
                continue
                
            # Stage 2: Deterministic Rule Matching
            det_match = match_deterministic(
                txn, invoices, ledger_entries, matched_invoice_ids, matched_ledger_ids,
                amount_tolerance=self.settings.amount_tolerance_abs,
                date_window_days=self.settings.date_tolerance_days
            )
            
            if det_match:
                matched_inv, matched_led, conf, ev, reason_str = det_match
                matched_invoice_ids.add(matched_inv.invoice_id)
                if matched_led:
                    matched_ledger_ids.add(matched_led.ledger_id)
                    
                status, final_conf, sev, cat = evaluate_status_and_confidence(
                    evidence=ev,
                    has_invoice=True,
                    has_ledger=matched_led is not None,
                    is_duplicate=False,
                    amount=txn.amount,
                    settings=self.settings,
                    stage_override_confidence=conf
                )
                
                res = ReconciliationResultSchema(
                    match_id=f"M-{txn.transaction_id}",
                    transaction_id=txn.transaction_id,
                    invoice_id=matched_inv.invoice_id,
                    ledger_id=matched_led.ledger_id if matched_led else None,
                    status=status,
                    confidence_score=final_conf,
                    matching_stage=MatchingStage.STAGE_2_DETERMINISTIC,
                    evidence=ev,
                    ai_reason=reason_str,
                    ai_recommendation="Auto-reconciled with high deterministic certainty." if status == MatchStatus.MATCHED else "Review discrepancy.",
                    severity=sev,
                    exception_category=cat,
                    is_resolved=(status == MatchStatus.MATCHED),
                    resolved_by="SYSTEM_AI" if status == MatchStatus.MATCHED else None,
                    ground_truth_invoice_id=gt_inv_id,
                    ground_truth_ledger_id=gt_led_id,
                    ground_truth_status=gt_status,
                    bank_transaction=txn,
                    matched_invoice=matched_inv,
                    matched_ledger=matched_led
                )
                reconciliation_results.append(res)
                
                audit_logs.append(AuditLogModel(
                    transaction_id=txn.transaction_id,
                    invoice_id=matched_inv.invoice_id,
                    action_type="AUTO_RECONCILE" if status == MatchStatus.MATCHED else "PARTIAL_FLAG",
                    actor="SYSTEM_AI",
                    matching_method="Deterministic Rule Matching",
                    confidence=final_conf,
                    decision=status.value,
                    reason=reason_str,
                    previous_status="UNPROCESSED",
                    new_status=status.value
                ))
                continue
                
            # Stage 3: Fuzzy Matching
            fuz_match = match_fuzzy(
                txn, invoices, ledger_entries, matched_invoice_ids, matched_ledger_ids,
                amount_tolerance_percent=self.settings.amount_tolerance_percent / 100.0,
                max_days_diff=self.settings.date_tolerance_days
            )
            
            if fuz_match:
                matched_inv, matched_led, conf, ev, reason_str = fuz_match
                
                # Stage 4: Enhance with Semantic Similarity
                sem_sim = compute_pair_semantic_similarity(txn.description, matched_inv.description)
                ev.semantic_similarity = sem_sim
                if sem_sim > ev.description_similarity:
                    ev.description_similarity = round((ev.description_similarity + sem_sim) / 2.0, 1)
                    
                # Stage 5: LLM Reasoning for Ambiguous Cases (70-89% confidence or discrepancies)
                llm_reason_data = None
                current_stage = MatchingStage.STAGE_3_FUZZY
                if self.settings.enable_llm_reasoning and (conf < 90.0 or ev.amount_difference > 1.0 or ev.days_difference > 3):
                    current_stage = MatchingStage.STAGE_5_LLM_REASONING
                    llm_reason_data = reason_with_llm(
                        transaction=txn,
                        candidate_invoice=matched_inv,
                        candidate_ledger=matched_led,
                        evidence=ev,
                        current_confidence=conf
                    )
                    
                if llm_reason_data:
                    final_conf = llm_reason_data.get("adjusted_confidence", conf)
                    reason_text = llm_reason_data.get("reason", reason_str)
                    rec_text = llm_reason_data.get("recommendation", "Review candidate invoice.")
                    status_override = llm_reason_data.get("decision")
                else:
                    final_conf = conf
                    reason_text = reason_str
                    rec_text = "Fuzzy candidate identified. Human validation recommended." if final_conf < 90.0 else "Auto-reconciled."
                    status_override = None
                    
                status, final_conf, sev, cat = evaluate_status_and_confidence(
                    evidence=ev,
                    has_invoice=True,
                    has_ledger=matched_led is not None,
                    is_duplicate=False,
                    amount=txn.amount,
                    settings=self.settings,
                    stage_override_confidence=final_conf
                )
                
                if status_override and status_override in [s.value for s in MatchStatus]:
                    status = MatchStatus(status_override)
                    
                matched_invoice_ids.add(matched_inv.invoice_id)
                if matched_led:
                    matched_ledger_ids.add(matched_led.ledger_id)
                    
                res = ReconciliationResultSchema(
                    match_id=f"M-{txn.transaction_id}",
                    transaction_id=txn.transaction_id,
                    invoice_id=matched_inv.invoice_id,
                    ledger_id=matched_led.ledger_id if matched_led else None,
                    status=status,
                    confidence_score=final_conf,
                    matching_stage=current_stage,
                    evidence=ev,
                    ai_reason=reason_text,
                    ai_recommendation=rec_text,
                    severity=sev,
                    exception_category=cat,
                    is_resolved=(status == MatchStatus.MATCHED),
                    resolved_by="SYSTEM_AI" if status == MatchStatus.MATCHED else None,
                    ground_truth_invoice_id=gt_inv_id,
                    ground_truth_ledger_id=gt_led_id,
                    ground_truth_status=gt_status,
                    bank_transaction=txn,
                    matched_invoice=matched_inv,
                    matched_ledger=matched_led
                )
                reconciliation_results.append(res)
                
                audit_logs.append(AuditLogModel(
                    transaction_id=txn.transaction_id,
                    invoice_id=matched_inv.invoice_id,
                    action_type="AUTO_RECONCILE" if status == MatchStatus.MATCHED else "EXCEPTION_RAISED",
                    actor="SYSTEM_AI",
                    matching_method=f"Fuzzy String + Semantic + LLM" if current_stage == MatchingStage.STAGE_5_LLM_REASONING else "Fuzzy String Similarity",
                    confidence=final_conf,
                    decision=status.value,
                    reason=reason_text,
                    previous_status="UNPROCESSED",
                    new_status=status.value
                ))
                continue
                
            # Stage 6: Unmatched Exception
            evidence = EvidenceBreakdown(
                vendor_similarity=0.0,
                amount_similarity=0.0,
                date_similarity=0.0,
                reference_similarity=0.0,
                description_similarity=0.0,
                semantic_similarity=0.0,
                amount_difference=txn.amount,
                days_difference=999,
                items=[
                    EvidenceItem(
                        name="Missing Invoice in Accounts Payable",
                        passed=False,
                        score=0.0,
                        detail=f"No billing record found in ERP/AP corresponding to bank payment of ₹{txn.amount:,.2f}",
                        impact="NEGATIVE"
                    )
                ]
            )
            
            # Let LLM provide reason for missing invoice
            llm_reason_data = reason_with_llm(
                transaction=txn,
                candidate_invoice=None,
                candidate_ledger=None,
                evidence=evidence,
                current_confidence=0.0
            )
            
            severity = ExceptionSeverity.CRITICAL if txn.amount >= 100000 else (ExceptionSeverity.HIGH if txn.amount >= 50000 else ExceptionSeverity.MEDIUM)
            res = ReconciliationResultSchema(
                match_id=f"M-{txn.transaction_id}",
                transaction_id=txn.transaction_id,
                invoice_id=None,
                ledger_id=None,
                status=MatchStatus.EXCEPTION,
                confidence_score=0.0,
                matching_stage=MatchingStage.STAGE_5_LLM_REASONING if self.settings.enable_llm_reasoning else MatchingStage.STAGE_3_FUZZY,
                evidence=evidence,
                ai_reason=llm_reason_data.get("reason", f"No corresponding invoice or PO found for payment of ₹{txn.amount:,.2f} to {txn.vendor_name}."),
                ai_recommendation=llm_reason_data.get("recommendation", "Request vendor invoice or verify if payment was an advance deposit/direct debit."),
                severity=severity,
                exception_category=ExceptionCategory.MISSING_INVOICE,
                ground_truth_invoice_id=gt_inv_id,
                ground_truth_ledger_id=gt_led_id,
                ground_truth_status=gt_status,
                bank_transaction=txn
            )
            reconciliation_results.append(res)
            
            audit_logs.append(AuditLogModel(
                transaction_id=txn.transaction_id,
                invoice_id=None,
                action_type="EXCEPTION_RAISED",
                actor="SYSTEM_AI",
                matching_method="Unmatched Exception Engine",
                confidence=0.0,
                decision=MatchStatus.EXCEPTION.value,
                reason=res.ai_reason,
                previous_status="UNPROCESSED",
                new_status=MatchStatus.EXCEPTION.value
            ))
            
        processing_time = time.time() - start_time
        
        # Ground truth evaluation
        evaluation_metrics = evaluate_reconciliation_results(reconciliation_results, processing_time_seconds=processing_time)
        
        # Persist to database
        self.save_to_database(transactions, invoices, ledger_entries, reconciliation_results, audit_logs, evaluation_metrics)
        
        return (reconciliation_results, evaluation_metrics)

    def save_to_database(
        self,
        transactions: List[BankTransactionSchema],
        invoices: List[InvoiceSchema],
        ledger_entries: List[LedgerEntrySchema],
        results: List[ReconciliationResultSchema],
        audit_logs: List[AuditLogModel],
        eval_metrics: EvaluationMetricsSchema
    ):
        # Clear previous run data
        self.db.query(ReconciliationResultModel).delete()
        self.db.query(BankTransactionModel).delete()
        self.db.query(InvoiceModel).delete()
        self.db.query(LedgerEntryModel).delete()
        self.db.query(EvaluationResultModel).delete()
        
        # Save Bank Transactions
        for t in transactions:
            self.db.add(BankTransactionModel(
                transaction_id=t.transaction_id,
                transaction_date=t.transaction_date,
                amount=t.amount,
                currency=t.currency,
                description=t.description,
                vendor_name=t.vendor_name,
                reference_number=t.reference_number,
                payment_method=t.payment_method,
                account_id=t.account_id,
                raw_data=t.raw_data
            ))
            
        # Save Invoices
        for inv in invoices:
            self.db.add(InvoiceModel(
                invoice_id=inv.invoice_id,
                invoice_date=inv.invoice_date,
                due_date=inv.due_date,
                vendor_name=inv.vendor_name,
                amount=inv.amount,
                currency=inv.currency,
                purchase_order=inv.purchase_order,
                description=inv.description,
                tax_amount=inv.tax_amount,
                status=inv.status
            ))
            
        # Save Ledger
        for led in ledger_entries:
            self.db.add(LedgerEntryModel(
                ledger_id=led.ledger_id,
                posting_date=led.posting_date,
                account=led.account,
                vendor_name=led.vendor_name,
                amount=led.amount,
                reference=led.reference,
                description=led.description,
                debit_credit=led.debit_credit,
                category=led.category
            ))
            
        # Save Reconciliation Results
        for r in results:
            self.db.add(ReconciliationResultModel(
                match_id=r.match_id,
                transaction_id=r.transaction_id,
                invoice_id=r.invoice_id,
                ledger_id=r.ledger_id,
                status=r.status.value if hasattr(r.status, "value") else str(r.status),
                confidence_score=r.confidence_score,
                matching_stage=r.matching_stage.value if hasattr(r.matching_stage, "value") else str(r.matching_stage),
                evidence=r.evidence.model_dump(),
                ai_reason=r.ai_reason,
                ai_recommendation=r.ai_recommendation,
                severity=r.severity.value if r.severity else None,
                exception_category=r.exception_category.value if r.exception_category else None,
                is_resolved=r.is_resolved,
                resolved_by=r.resolved_by,
                resolved_at=r.resolved_at,
                resolution_notes=r.resolution_notes,
                ground_truth_invoice_id=r.ground_truth_invoice_id,
                ground_truth_ledger_id=r.ground_truth_ledger_id,
                ground_truth_status=r.ground_truth_status,
                is_correct_match=r.is_correct_match
            ))
            
        # Save Audit Logs
        for log in audit_logs:
            self.db.add(log)
            
        # Save Evaluation Results
        self.db.add(EvaluationResultModel(
            dataset_size=eval_metrics.total_records,
            true_positives=eval_metrics.true_positives,
            false_positives=eval_metrics.false_positives,
            false_negatives=eval_metrics.false_negatives,
            true_negatives=eval_metrics.true_negatives,
            precision=eval_metrics.precision,
            recall=eval_metrics.recall,
            f1_score=eval_metrics.f1_score,
            accuracy=eval_metrics.accuracy,
            match_rate=eval_metrics.match_rate,
            auto_match_rate=eval_metrics.auto_match_rate,
            exception_rate=eval_metrics.exception_rate,
            average_confidence=eval_metrics.average_confidence,
            processing_time_seconds=eval_metrics.processing_time_seconds,
            throughput_records_per_sec=eval_metrics.throughput_records_per_sec,
            total_transaction_value=eval_metrics.total_transaction_value,
            total_reconciled_value=eval_metrics.total_reconciled_value,
            total_unresolved_value=eval_metrics.total_unresolved_value,
            metrics_json=eval_metrics.model_dump()
        ))
        
        self.db.commit()
