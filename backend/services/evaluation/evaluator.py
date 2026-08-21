from typing import List, Dict, Any
from backend.models.schemas import (
    ReconciliationResultSchema, EvaluationMetricsSchema,
    MatchStatus, ConfusionMatrix
)

def evaluate_reconciliation_results(
    results: List[ReconciliationResultSchema],
    processing_time_seconds: float = 1.0
) -> EvaluationMetricsSchema:
    total_records = len(results)
    if total_records == 0:
        return EvaluationMetricsSchema(
            total_records=0,
            true_positives=0,
            false_positives=0,
            false_negatives=0,
            true_negatives=0,
            precision=0.0,
            recall=0.0,
            f1_score=0.0,
            accuracy=0.0,
            match_rate=0.0,
            auto_match_rate=0.0,
            exception_rate=0.0,
            average_confidence=0.0,
            processing_time_seconds=processing_time_seconds,
            throughput_records_per_sec=0.0,
            total_transaction_value=0.0,
            total_reconciled_value=0.0,
            total_unresolved_value=0.0,
            error_breakdown={},
            stage_breakdown={}
        )
        
    tp = 0
    fp = 0
    fn = 0
    tn = 0
    
    total_value = 0.0
    reconciled_value = 0.0
    unresolved_value = 0.0
    confidence_sum = 0.0
    
    matched_count = 0
    partial_count = 0
    exception_count = 0
    
    error_breakdown = {}
    stage_breakdown = {}
    
    for r in results:
        amount = r.bank_transaction.amount if r.bank_transaction else 0.0
        total_value += amount
        confidence_sum += r.confidence_score
        
        # Track stages
        stage_name = r.matching_stage.value if hasattr(r.matching_stage, "value") else str(r.matching_stage)
        stage_breakdown[stage_name] = stage_breakdown.get(stage_name, 0) + 1
        
        # Track status counts
        if r.status == MatchStatus.MATCHED:
            matched_count += 1
            reconciled_value += amount
        elif r.status == MatchStatus.PARTIAL_MATCH:
            partial_count += 1
            unresolved_value += amount
        else:
            exception_count += 1
            unresolved_value += amount
            
        # Ground Truth Evaluation
        gt_inv = r.ground_truth_invoice_id
        gt_status = r.ground_truth_status or "MATCHED"
        pred_inv = r.invoice_id
        
        is_pred_matched = r.status in [MatchStatus.MATCHED, MatchStatus.PARTIAL_MATCH]
        is_gt_matched = gt_inv is not None and gt_status in ["MATCHED", "PARTIAL_MATCH"]
        
        if is_pred_matched and is_gt_matched:
            if pred_inv == gt_inv:
                tp += 1
                r.is_correct_match = True
            else:
                fp += 1
                r.is_correct_match = False
                error_breakdown["WRONG_INVOICE_CANDIDATE"] = error_breakdown.get("WRONG_INVOICE_CANDIDATE", 0) + 1
        elif is_pred_matched and not is_gt_matched:
            fp += 1
            r.is_correct_match = False
            error_breakdown["MATCHED_NON_EXISTENT_INVOICE"] = error_breakdown.get("MATCHED_NON_EXISTENT_INVOICE", 0) + 1
        elif not is_pred_matched and is_gt_matched:
            fn += 1
            r.is_correct_match = False
            cat_name = r.exception_category.value if r.exception_category else "MISSED_MATCH"
            error_breakdown[cat_name] = error_breakdown.get(cat_name, 0) + 1
        else: # Both agreed it was an exception / duplicate / unmatched
            tn += 1
            r.is_correct_match = True
            
    # Calculate performance metrics
    precision = (tp / (tp + fp) * 100.0) if (tp + fp) > 0 else 100.0
    recall = (tp / (tp + fn) * 100.0) if (tp + fn) > 0 else 100.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0
    accuracy = ((tp + tn) / total_records * 100.0) if total_records > 0 else 0.0
    
    match_rate = ((matched_count + partial_count) / total_records * 100.0) if total_records > 0 else 0.0
    auto_match_rate = (matched_count / total_records * 100.0) if total_records > 0 else 0.0
    exception_rate = (exception_count / total_records * 100.0) if total_records > 0 else 0.0
    avg_conf = (confidence_sum / total_records) if total_records > 0 else 0.0
    
    throughput = round(total_records / max(0.001, processing_time_seconds), 1)
    
    return EvaluationMetricsSchema(
        total_records=total_records,
        true_positives=tp,
        false_positives=fp,
        false_negatives=fn,
        true_negatives=tn,
        precision=round(precision, 1),
        recall=round(recall, 1),
        f1_score=round(f1, 1),
        accuracy=round(accuracy, 1),
        match_rate=round(match_rate, 1),
        auto_match_rate=round(auto_match_rate, 1),
        exception_rate=round(exception_rate, 1),
        average_confidence=round(avg_conf, 1),
        processing_time_seconds=round(processing_time_seconds, 2),
        throughput_records_per_sec=throughput,
        total_transaction_value=round(total_value, 2),
        total_reconciled_value=round(reconciled_value, 2),
        total_unresolved_value=round(unresolved_value, 2),
        error_breakdown=error_breakdown,
        stage_breakdown=stage_breakdown
    )
