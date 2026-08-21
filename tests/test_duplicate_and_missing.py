import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from backend.models.database import Base, SettingsModel
from backend.models.schemas import BankTransactionSchema, InvoiceSchema, MatchStatus, ExceptionCategory
from backend.services.reconciliation.engine import ReconciliationEngine

def get_test_db():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    db = Session()
    db.add(SettingsModel(id=1))
    db.commit()
    return db

def test_duplicate_transaction_detection():
    db = get_test_db()
    engine = ReconciliationEngine(db)
    
    txns = [
        BankTransactionSchema(
            transaction_id="TXN-DUP-1",
            transaction_date="2026-08-10",
            amount=25000.0,
            vendor_name="SWIGGY",
            description="UPI/SWIGGY CORPORATE - Meals",
            reference_number="REF555111"
        ),
        BankTransactionSchema(
            transaction_id="TXN-DUP-2",
            transaction_date="2026-08-10",
            amount=25000.0, # Same amount, vendor, date, ref
            vendor_name="SWIGGY",
            description="UPI/SWIGGY CORPORATE - Meals (DUPLICATE)",
            reference_number="REF555111"
        )
    ]
    
    invoices = [
        InvoiceSchema(
            invoice_id="INV-SWIGGY-1",
            invoice_date="2026-08-09",
            vendor_name="SWIGGY",
            amount=25000.0,
            description="Pantry Catering"
        )
    ]
    
    results, eval_metrics = engine.run_reconciliation(txns, invoices, [])
    dup_res = [r for r in results if r.status == MatchStatus.DUPLICATE]
    assert len(dup_res) >= 1
    assert dup_res[0].exception_category == ExceptionCategory.DUPLICATE_TRANSACTION

def test_missing_invoice_detection():
    db = get_test_db()
    engine = ReconciliationEngine(db)
    
    txns = [
        BankTransactionSchema(
            transaction_id="TXN-MISSING-1",
            transaction_date="2026-08-15",
            amount=150000.0,
            vendor_name="UNKNOWN THIRD PARTY",
            description="DIRECT WIRE TO UNKNOWN BENEFICIARY"
        )
    ]
    
    results, eval_metrics = engine.run_reconciliation(txns, [], []) # No invoices
    assert len(results) == 1
    assert results[0].status == MatchStatus.EXCEPTION
    assert results[0].exception_category == ExceptionCategory.MISSING_INVOICE
    assert results[0].confidence_score == 0.0
