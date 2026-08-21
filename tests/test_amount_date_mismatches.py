import pytest
from backend.models.schemas import BankTransactionSchema, InvoiceSchema, ReconciliationSettingsSchema
from backend.services.matching.fuzzy import match_fuzzy
from backend.services.reconciliation.confidence import evaluate_status_and_confidence

def test_amount_mismatch_detection():
    txn = BankTransactionSchema(
        transaction_id="TXN-301",
        transaction_date="2026-08-10",
        amount=49500.0, # ₹500 difference (TDS or Bank fee)
        currency="INR",
        description="NEFT/TATA CONSULTANCY SERVICES - Consulting",
        vendor_name="TATA CONSULTANCY SERVICES",
        reference_number="REF556677",
        payment_method="NEFT"
    )
    
    invoices = [
        InvoiceSchema(
            invoice_id="INV-2026-88",
            invoice_date="2026-08-08",
            vendor_name="TATA CONSULTANCY SERVICES",
            amount=50000.0, # Invoice amount
            currency="INR",
            description="Consulting Services"
        )
    ]
    
    match = match_fuzzy(txn, invoices, [], set(), set())
    assert match is not None
    inv, led, score, ev, reason = match
    assert ev.amount_difference == 500.0
    
    status, conf, sev, cat = evaluate_status_and_confidence(
        evidence=ev,
        has_invoice=True,
        has_ledger=False,
        is_duplicate=False,
        amount=txn.amount,
        settings=ReconciliationSettingsSchema()
    )
    assert status.value in ["PARTIAL_MATCH", "EXCEPTION"]
    assert cat.value == "AMOUNT_MISMATCH"

def test_date_mismatch_detection():
    txn = BankTransactionSchema(
        transaction_id="TXN-302",
        transaction_date="2026-08-20", # 10 days later
        amount=35000.0,
        currency="INR",
        description="NEFT/DELL TECHNOLOGIES - Laptops",
        vendor_name="DELL TECHNOLOGIES",
        reference_number="REF990011",
        payment_method="NEFT"
    )
    
    invoices = [
        InvoiceSchema(
            invoice_id="INV-2026-33",
            invoice_date="2026-08-08", # 12 days earlier
            vendor_name="DELL TECHNOLOGIES",
            amount=35000.0,
            currency="INR",
            description="Developer Laptops"
        )
    ]
    
    match = match_fuzzy(txn, invoices, [], set(), set(), max_days_diff=15)
    assert match is not None
    inv, led, score, ev, reason = match
    assert ev.days_difference == 12
