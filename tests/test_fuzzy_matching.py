import pytest
from backend.models.schemas import BankTransactionSchema, InvoiceSchema
from backend.services.matching.fuzzy import match_fuzzy, compute_string_similarity

def test_fuzzy_string_similarity():
    sim = compute_string_similarity("Amazon Marketplace India", "AMZN MKTPLACE")
    assert sim >= 70.0
    
    sim2 = compute_string_similarity("ACME CONSULTING PVT LTD", "ACME CONSULTING")
    assert sim2 >= 85.0

def test_fuzzy_matching_vendor_variation():
    txn = BankTransactionSchema(
        transaction_id="TXN-201",
        transaction_date="2026-08-15",
        amount=78000.0,
        currency="INR",
        description="POS/GOOGLE CLOUD INDIA - BigQuery compute",
        vendor_name="GOOGLE CLOUD INDIA",
        reference_number="REF778899",
        payment_method="CORPORATE_CARD"
    )
    
    invoices = [
        InvoiceSchema(
            invoice_id="INV-2026-55",
            invoice_date="2026-08-14",
            vendor_name="GOOGLE",
            amount=78000.0,
            currency="INR",
            description="Google Enterprise Cloud Infrastructure"
        )
    ]
    
    match = match_fuzzy(txn, invoices, [], set(), set())
    assert match is not None
    inv, led, score, ev, reason = match
    assert inv.invoice_id == "INV-2026-55"
    assert ev.vendor_similarity >= 70.0
    assert score >= 75.0
