from typing import List, Optional, Tuple, Dict, Any
from datetime import date
from backend.models.schemas import (
    BankTransactionSchema, InvoiceSchema, LedgerEntrySchema,
    MatchingStage, EvidenceBreakdown, EvidenceItem
)
from backend.services.reconciliation.normalizer import (
    normalize_vendor_name, normalize_amount, normalize_date,
    normalize_reference, normalize_description
)

def match_deterministic(
    transaction: BankTransactionSchema,
    invoices: List[InvoiceSchema],
    ledger_entries: List[LedgerEntrySchema],
    matched_invoice_ids: set,
    matched_ledger_ids: set,
    amount_tolerance: float = 0.01,
    date_window_days: int = 2
) -> Optional[Tuple[InvoiceSchema, Optional[LedgerEntrySchema], float, EvidenceBreakdown, str]]:
    txn_amount = normalize_amount(transaction.amount)
    txn_date = normalize_date(transaction.transaction_date)
    txn_vendor = normalize_vendor_name(transaction.vendor_name)
    txn_ref = normalize_reference(transaction.reference_number)
    txn_desc = normalize_description(transaction.description)
    
    for inv in invoices:
        if inv.invoice_id in matched_invoice_ids:
            continue
            
        inv_amount = normalize_amount(inv.amount)
        inv_date = normalize_date(inv.invoice_date)
        inv_vendor = normalize_vendor_name(inv.vendor_name)
        inv_po = normalize_reference(inv.purchase_order)
        inv_id_clean = normalize_reference(inv.invoice_id)
        
        # 1. Exact Reference Match
        ref_match = False
        if txn_ref and (txn_ref == inv_po or txn_ref == inv_id_clean):
            ref_match = True
        elif inv.invoice_id.upper() in transaction.description.upper():
            ref_match = True
            
        # 2. Amount and Date check
        amount_diff = abs(txn_amount - inv_amount)
        days_diff = abs((txn_date - inv_date).days) if (txn_date and inv_date) else 999
        
        # Check rule A: Exact reference + amount match
        if ref_match and amount_diff <= amount_tolerance:
            confidence = 99.0 if days_diff <= 3 else 95.0
            evidence = EvidenceBreakdown(
                vendor_similarity=100.0 if txn_vendor == inv_vendor else 90.0,
                amount_similarity=100.0,
                date_similarity=100.0 if days_diff <= 1 else 90.0,
                reference_similarity=100.0,
                description_similarity=95.0,
                semantic_similarity=95.0,
                amount_difference=amount_diff,
                days_difference=days_diff,
                items=[
                    EvidenceItem(name="Exact Reference / ID", passed=True, score=100.0, detail=f"Matched PO/Invoice reference {inv.invoice_id}", impact="POSITIVE"),
                    EvidenceItem(name="Exact Amount", passed=True, score=100.0, detail=f"Both records are ₹{txn_amount:,.2f}", impact="POSITIVE"),
                    EvidenceItem(name="Date Alignment", passed=days_diff <= 3, score=95.0, detail=f"{days_diff} day offset", impact="POSITIVE")
                ]
            )
            matched_ledger = find_matching_ledger(transaction, inv, ledger_entries, matched_ledger_ids)
            return (inv, matched_ledger, confidence, evidence, f"Deterministic exact match: Reference {inv.invoice_id} and amount ₹{txn_amount:,.2f} aligned.")
            
        # Check rule B: Exact vendor + exact amount + close date (<= 2 days)
        if txn_vendor and inv_vendor and txn_vendor == inv_vendor and amount_diff <= amount_tolerance and days_diff <= date_window_days:
            confidence = 98.0 if days_diff == 0 else 96.0
            evidence = EvidenceBreakdown(
                vendor_similarity=100.0,
                amount_similarity=100.0,
                date_similarity=100.0 if days_diff == 0 else 95.0,
                reference_similarity=80.0 if txn_ref else 50.0,
                description_similarity=90.0,
                semantic_similarity=90.0,
                amount_difference=amount_diff,
                days_difference=days_diff,
                items=[
                    EvidenceItem(name="Exact Vendor Name", passed=True, score=100.0, detail=f"Vendor \"{transaction.vendor_name}\" matches {inv.vendor_name}", impact="POSITIVE"),
                    EvidenceItem(name="Exact Amount", passed=True, score=100.0, detail=f"Exact match of ₹{txn_amount:,.2f}", impact="POSITIVE"),
                    EvidenceItem(name="Date Proximity", passed=True, score=100.0 if days_diff == 0 else 95.0, detail=f"Posted within {days_diff} days", impact="POSITIVE")
                ]
            )
            matched_ledger = find_matching_ledger(transaction, inv, ledger_entries, matched_ledger_ids)
            return (inv, matched_ledger, confidence, evidence, f"Deterministic rule match: Exact vendor ({txn_vendor}), exact amount (₹{txn_amount:,.2f}), and date proximity ({days_diff}d).")
            
    return None

def find_matching_ledger(
    transaction: BankTransactionSchema,
    invoice: Optional[InvoiceSchema],
    ledger_entries: List[LedgerEntrySchema],
    matched_ledger_ids: set
) -> Optional[LedgerEntrySchema]:
    txn_amount = normalize_amount(transaction.amount)
    txn_vendor = normalize_vendor_name(transaction.vendor_name)
    txn_date = normalize_date(transaction.transaction_date)
    txn_ref = normalize_reference(transaction.reference_number)
    
    for led in ledger_entries:
        if led.ledger_id in matched_ledger_ids:
            continue
        led_amount = normalize_amount(led.amount)
        led_vendor = normalize_vendor_name(led.vendor_name)
        led_ref = normalize_reference(led.reference)
        led_date = normalize_date(led.posting_date)
        
        # 1. Direct reference match
        if (txn_ref and led_ref and txn_ref == led_ref) or (invoice and invoice.invoice_id and invoice.invoice_id in (led.description or '')):
            if abs(txn_amount - led_amount) <= 1.0:
                return led
                
        # 2. Vendor + Amount + Date proximity
        if led_vendor and txn_vendor and (led_vendor == txn_vendor or txn_vendor in led_vendor) and abs(txn_amount - led_amount) <= 1.0:
            days = abs((txn_date - led_date).days) if (txn_date and led_date) else 99
            if days <= 4:
                return led
    return None
