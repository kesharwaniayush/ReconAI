from typing import List, Optional, Tuple, Dict, Any
from datetime import date
from rapidfuzz import fuzz
from backend.models.schemas import (
    BankTransactionSchema, InvoiceSchema, LedgerEntrySchema,
    MatchingStage, EvidenceBreakdown, EvidenceItem
)
from backend.services.reconciliation.normalizer import (
    normalize_vendor_name, normalize_amount, normalize_date,
    normalize_reference, normalize_description
)
from backend.services.matching.deterministic import find_matching_ledger

def compute_string_similarity(s1: str, s2: str) -> float:
    if not s1 or not s2:
        return 0.0
    s1_clean = s1.strip().upper()
    s2_clean = s2.strip().upper()
    if s1_clean == s2_clean:
        return 100.0
    # Composite of token sort, token set, and ratio
    sort_ratio = fuzz.token_sort_ratio(s1_clean, s2_clean)
    set_ratio = fuzz.token_set_ratio(s1_clean, s2_clean)
    part_ratio = fuzz.partial_ratio(s1_clean, s2_clean)
    return round((0.45 * sort_ratio + 0.35 * set_ratio + 0.20 * part_ratio), 2)

def match_fuzzy(
    transaction: BankTransactionSchema,
    invoices: List[InvoiceSchema],
    ledger_entries: List[LedgerEntrySchema],
    matched_invoice_ids: set,
    matched_ledger_ids: set,
    amount_tolerance_percent: float = 0.02, # 2% tolerance
    max_days_diff: int = 7
) -> Optional[Tuple[InvoiceSchema, Optional[LedgerEntrySchema], float, EvidenceBreakdown, str]]:
    txn_amount = normalize_amount(transaction.amount)
    txn_date = normalize_date(transaction.transaction_date)
    txn_vendor_norm = normalize_vendor_name(transaction.vendor_name)
    txn_vendor_raw = transaction.vendor_name or ''
    txn_desc_norm = normalize_description(transaction.description)
    txn_ref = normalize_reference(transaction.reference_number)
    
    scored_candidates = []
    
    for inv in invoices:
        if inv.invoice_id in matched_invoice_ids:
            continue
            
        inv_amount = normalize_amount(inv.amount)
        inv_date = normalize_date(inv.invoice_date)
        inv_vendor_norm = normalize_vendor_name(inv.vendor_name)
        inv_vendor_raw = inv.vendor_name or ''
        inv_desc_norm = normalize_description(inv.description)
        inv_po = normalize_reference(inv.purchase_order)
        inv_id_clean = normalize_reference(inv.invoice_id)
        
        # 1. Vendor Similarity
        vendor_sim_norm = compute_string_similarity(txn_vendor_norm, inv_vendor_norm)
        vendor_sim_raw = compute_string_similarity(txn_vendor_raw, inv_vendor_raw)
        vendor_sim = max(vendor_sim_norm, vendor_sim_raw)
        
        # 2. Description Similarity
        desc_sim = compute_string_similarity(txn_desc_norm, inv_desc_norm)
        
        # 3. Reference Similarity
        ref_sim = 0.0
        if txn_ref and (inv_po or inv_id_clean):
            ref_sim = max(
                compute_string_similarity(txn_ref, inv_po),
                compute_string_similarity(txn_ref, inv_id_clean)
            )
            
        # 4. Amount Similarity
        amount_diff = abs(txn_amount - inv_amount)
        if txn_amount > 0:
            diff_pct = (amount_diff / txn_amount) * 100
        else:
            diff_pct = 100.0
            
        if amount_diff == 0:
            amount_sim = 100.0
        elif diff_pct <= 1.0:
            amount_sim = 95.0
        elif diff_pct <= 5.0:
            amount_sim = 85.0
        elif diff_pct <= 10.0:
            amount_sim = 70.0
        else:
            amount_sim = max(0.0, 100.0 - diff_pct * 2)
            
        # 5. Date Similarity
        days_diff = abs((txn_date - inv_date).days) if (txn_date and inv_date) else 999
        if days_diff == 0:
            date_sim = 100.0
        elif days_diff == 1:
            date_sim = 95.0
        elif days_diff <= 3:
            date_sim = 85.0
        elif days_diff <= 7:
            date_sim = 70.0
        else:
            date_sim = max(0.0, 100.0 - (days_diff * 10))
            
        # Filter potential candidate
        is_candidate = (
            (vendor_sim >= 65.0 and days_diff <= max_days_diff) or
            (ref_sim >= 70.0 and days_diff <= max_days_diff) or
            (amount_sim >= 95.0 and vendor_sim >= 60.0 and days_diff <= max_days_diff)
        )
        
        if is_candidate:
            # Weighted fuzzy score
            composite_score = (
                0.35 * vendor_sim +
                0.30 * amount_sim +
                0.15 * date_sim +
                0.10 * ref_sim +
                0.10 * desc_sim
            )
            scored_candidates.append((composite_score, inv, vendor_sim, amount_sim, date_sim, ref_sim, desc_sim, amount_diff, days_diff))
            
    if not scored_candidates:
        return None
        
    scored_candidates.sort(key=lambda x: x[0], reverse=True)
    best_score, best_inv, v_sim, a_sim, d_sim, r_sim, de_sim, amt_diff, days_diff = scored_candidates[0]
    
    if best_score < 60.0:
        return None
        
    evidence_items = [
        EvidenceItem(
            name="Vendor String Match",
            passed=v_sim >= 75.0,
            score=v_sim,
            detail=f"{v_sim:.1f}% similarity between \"{transaction.vendor_name}\" and \"{best_inv.vendor_name}\"",
            impact="POSITIVE" if v_sim >= 75.0 else "NEUTRAL"
        ),
        EvidenceItem(
            name="Amount Variance",
            passed=amt_diff <= 1.0,
            score=a_sim,
            detail=f"Difference of ₹{amt_diff:,.2f} ({amt_diff/max(1, txn_amount)*100:.1f}%)",
            impact="POSITIVE" if amt_diff <= 1.0 else ("NEUTRAL" if amt_diff <= 500.0 else "NEGATIVE")
        ),
        EvidenceItem(
            name="Date Proximity",
            passed=days_diff <= 3,
            score=d_sim,
            detail=f"{days_diff} day(s) offset between transaction and invoice",
            impact="POSITIVE" if days_diff <= 3 else "NEUTRAL"
        ),
        EvidenceItem(
            name="Description Similarity",
            passed=de_sim >= 60.0,
            score=de_sim,
            detail=f"{de_sim:.1f}% text similarity on transaction narrative",
            impact="POSITIVE" if de_sim >= 60.0 else "NEUTRAL"
        )
    ]
    
    evidence = EvidenceBreakdown(
        vendor_similarity=v_sim,
        amount_similarity=a_sim,
        date_similarity=d_sim,
        reference_similarity=r_sim,
        description_similarity=de_sim,
        semantic_similarity=de_sim,
        amount_difference=amt_diff,
        days_difference=days_diff,
        items=evidence_items
    )
    
    matched_ledger = find_matching_ledger(transaction, best_inv, ledger_entries, matched_ledger_ids)
    
    reason = (
        f"Fuzzy algorithm matched vendor \"{best_inv.vendor_name}\" ({v_sim:.1f}%) "
        f"with amount ₹{best_inv.amount:,.2f} (diff: ₹{amt_diff:,.2f}, {days_diff}d offset)."
    )
    
    return (best_inv, matched_ledger, round(best_score, 2), evidence, reason)
