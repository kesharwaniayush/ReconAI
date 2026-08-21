import pytest
from backend.models.schemas import BankTransactionSchema, InvoiceSchema, LedgerEntrySchema
from backend.services.matching.deterministic import match_deterministic

def test_deterministic_exact_reference_match():
    txn = BankTransactionSchema(
        transaction_id="TXN-101",
        transaction_date="2026-08-10",
        amount=50000.0,
        currency="INR",
        description="NEFT/ACME CONSULTING - INV-2026-01",
        vendor_name="ACME CONSULTING",
        reference_number="REF889900",
        payment_method="NEFT"
    )
    
    invoices = [
        InvoiceSchema(
            invoice_id="INV-2026-01",
            invoice_date="2026-08-09",
            vendor_name="ACME CONSULTING",
            amount=50000.0,
            currency="INR",
            purchase_order="REF889900",
            description="Professional Consulting Advisory"
        )
    ]
    
    match = match_deterministic(txn, invoices, [], set(), set())
    assert match is not None
    inv, led, conf, ev, reason = match
    assert inv.invoice_id == "INV-2026-01"
    assert conf >= 95.0
    assert ev.amount_difference == 0.0

def test_deterministic_exact_vendor_amount_date_match():
    txn = BankTransactionSchema(
        transaction_id="TXN-102",
        transaction_date="2026-08-12",
        amount=18500.0,
        currency="INR",
        description="UPI/AMAZON WEB SERVICES - Cloud",
        vendor_name="AWS",
        reference_number="REF123456",
        payment_method="UPI"
    )
    
    invoices = [
        InvoiceSchema(
            invoice_id="INV-2026-99",
            invoice_date="2026-08-12",
            vendor_name="AMAZON WEB SERVICES",
            amount=18500.0,
            currency="INR",
            description="Monthly Cloud Hosting"
        )
    ]
    
    match = match_deterministic(txn, invoices, [], set(), set())
    assert match is not None
    inv, led, conf, ev, reason = match
    assert inv.invoice_id == "INV-2026-99"
    assert conf >= 96.0
