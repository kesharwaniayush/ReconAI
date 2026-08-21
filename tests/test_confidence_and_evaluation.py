import pytest
from backend.models.schemas import (
    ReconciliationResultSchema, MatchStatus, MatchingStage,
    EvidenceBreakdown, BankTransactionSchema
)
from backend.services.evaluation.evaluator import evaluate_reconciliation_results

def test_evaluation_metrics_precision_recall_f1():
    # 2 true positives, 1 false positive, 1 false negative, 1 true negative
    results = [
        # TP 1
        ReconciliationResultSchema(
            match_id="M-1", transaction_id="TXN-1", invoice_id="INV-1",
            status=MatchStatus.MATCHED, confidence_score=95.0,
            matching_stage=MatchingStage.STAGE_2_DETERMINISTIC,
            evidence=EvidenceBreakdown(), ai_reason="", ai_recommendation="",
            ground_truth_invoice_id="INV-1", ground_truth_status="MATCHED",
            bank_transaction=BankTransactionSchema(transaction_id="TXN-1", transaction_date="2026-08-01", amount=10000.0, description="", vendor_name="V1")
        ),
        # TP 2
        ReconciliationResultSchema(
            match_id="M-2", transaction_id="TXN-2", invoice_id="INV-2",
            status=MatchStatus.MATCHED, confidence_score=92.0,
            matching_stage=MatchingStage.STAGE_3_FUZZY,
            evidence=EvidenceBreakdown(), ai_reason="", ai_recommendation="",
            ground_truth_invoice_id="INV-2", ground_truth_status="MATCHED",
            bank_transaction=BankTransactionSchema(transaction_id="TXN-2", transaction_date="2026-08-01", amount=20000.0, description="", vendor_name="V2")
        ),
        # FP (predicted matched to INV-3, but ground truth was INV-99)
        ReconciliationResultSchema(
            match_id="M-3", transaction_id="TXN-3", invoice_id="INV-3",
            status=MatchStatus.MATCHED, confidence_score=85.0,
            matching_stage=MatchingStage.STAGE_3_FUZZY,
            evidence=EvidenceBreakdown(), ai_reason="", ai_recommendation="",
            ground_truth_invoice_id="INV-99", ground_truth_status="MATCHED",
            bank_transaction=BankTransactionSchema(transaction_id="TXN-3", transaction_date="2026-08-01", amount=5000.0, description="", vendor_name="V3")
        ),
        # FN (predicted exception, but ground truth had valid match)
        ReconciliationResultSchema(
            match_id="M-4", transaction_id="TXN-4", invoice_id=None,
            status=MatchStatus.EXCEPTION, confidence_score=0.0,
            matching_stage=MatchingStage.STAGE_3_FUZZY,
            evidence=EvidenceBreakdown(), ai_reason="", ai_recommendation="",
            ground_truth_invoice_id="INV-4", ground_truth_status="MATCHED",
            bank_transaction=BankTransactionSchema(transaction_id="TXN-4", transaction_date="2026-08-01", amount=8000.0, description="", vendor_name="V4")
        ),
        # TN (predicted exception, and ground truth was indeed exception)
        ReconciliationResultSchema(
            match_id="M-5", transaction_id="TXN-5", invoice_id=None,
            status=MatchStatus.EXCEPTION, confidence_score=0.0,
            matching_stage=MatchingStage.STAGE_3_FUZZY,
            evidence=EvidenceBreakdown(), ai_reason="", ai_recommendation="",
            ground_truth_invoice_id=None, ground_truth_status="EXCEPTION",
            bank_transaction=BankTransactionSchema(transaction_id="TXN-5", transaction_date="2026-08-01", amount=12000.0, description="", vendor_name="V5")
        )
    ]
    
    metrics = evaluate_reconciliation_results(results, processing_time_seconds=0.5)
    assert metrics.total_records == 5
    assert metrics.true_positives == 2
    assert metrics.false_positives == 1
    assert metrics.false_negatives == 1
    assert metrics.true_negatives == 1
    assert metrics.precision == round(2 / 3 * 100, 1) # 66.7%
    assert metrics.recall == round(2 / 3 * 100, 1)    # 66.7%
    assert metrics.f1_score == round(2 / 3 * 100, 1)  # 66.7%
    assert metrics.match_rate == 60.0 # 3 out of 5 matched
