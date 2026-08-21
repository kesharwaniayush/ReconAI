from typing import Dict, Any, Optional, Tuple
from backend.models.schemas import (
    MatchStatus, ExceptionSeverity, ExceptionCategory,
    ReconciliationSettingsSchema, EvidenceBreakdown, EvidenceItem
)

def evaluate_status_and_confidence(
    evidence: EvidenceBreakdown,
    has_invoice: bool,
    has_ledger: bool,
    is_duplicate: bool,
    amount: float,
    settings: ReconciliationSettingsSchema,
    stage_override_confidence: Optional[float] = None
) -> Tuple[MatchStatus, float, Optional[ExceptionSeverity], Optional[ExceptionCategory]]:
    if is_duplicate:
        return (MatchStatus.DUPLICATE, 98.0, ExceptionSeverity.CRITICAL, ExceptionCategory.DUPLICATE_TRANSACTION)
        
    if not has_invoice:
        severity = ExceptionSeverity.CRITICAL if amount >= 100000 else (ExceptionSeverity.HIGH if amount >= 50000 else ExceptionSeverity.MEDIUM)
        return (MatchStatus.EXCEPTION, 0.0, severity, ExceptionCategory.MISSING_INVOICE)
        
    # Calculate composite score from weights
    calculated_score = (
        settings.vendor_weight * evidence.vendor_similarity +
        settings.amount_weight * evidence.amount_similarity +
        settings.date_weight * evidence.date_similarity +
        settings.reference_weight * evidence.reference_similarity +
        settings.description_weight * evidence.description_similarity
    )
    
    final_score = stage_override_confidence if stage_override_confidence is not None else calculated_score
    final_score = round(min(100.0, max(0.0, final_score)), 2)
    
    # Check specific discrepancy types
    amt_diff = evidence.amount_difference
    days_diff = evidence.days_difference
    
    if final_score >= settings.auto_match_threshold and amt_diff <= settings.amount_tolerance_abs:
        return (MatchStatus.MATCHED, final_score, None, None)
    elif final_score >= settings.partial_match_threshold or (amt_diff > 0 and amt_diff <= 2500 and evidence.vendor_similarity >= 80):
        # Partial match category
        cat = ExceptionCategory.AMOUNT_MISMATCH if amt_diff > settings.amount_tolerance_abs else ExceptionCategory.DATE_MISMATCH
        severity = ExceptionSeverity.HIGH if amount >= 100000 else (ExceptionSeverity.MEDIUM if amount >= 25000 else ExceptionSeverity.LOW)
        return (MatchStatus.PARTIAL_MATCH, final_score, severity, cat)
    else:
        # Exception category
        if evidence.vendor_similarity < 60:
            cat = ExceptionCategory.UNKNOWN_VENDOR
        elif amt_diff > 5000:
            cat = ExceptionCategory.AMOUNT_MISMATCH
        else:
            cat = ExceptionCategory.UNMATCHED_CANDIDATE
            
        severity = ExceptionSeverity.CRITICAL if amount >= 100000 else (ExceptionSeverity.HIGH if amount >= 50000 else ExceptionSeverity.MEDIUM)
        return (MatchStatus.EXCEPTION, final_score, severity, cat)
