import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from backend.models.database import Base, SettingsModel, BankTransactionModel, ReconciliationResultModel
from backend.models.schemas import ChatRequest
from backend.services.ai.controller_chat import process_controller_chat

def test_controller_chat_transaction_lookup():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    db = Session()
    
    txn = BankTransactionModel(
        transaction_id="TXN-1042",
        transaction_date="2026-08-15",
        amount=50000.0,
        currency="INR",
        vendor_name="ACME CONSULTING",
        description="NEFT/ACME - Advisory Services",
        payment_method="NEFT"
    )
    db.add(txn)
    
    res = ReconciliationResultModel(
        match_id="M-TXN-1042",
        transaction_id="TXN-1042",
        invoice_id="INV-2031",
        status="PARTIAL_MATCH",
        confidence_score=87.0,
        matching_stage="STAGE_3_FUZZY",
        evidence={"vendor_similarity": 96.0, "amount_difference": 500.0, "days_difference": 1},
        ai_reason="Vendor and dates match, amount differs by ₹500",
        ai_recommendation="Human review required"
    )
    db.add(res)
    db.commit()
    
    req = ChatRequest(query="Why was TXN-1042 not matched?")
    resp = process_controller_chat(req, db)
    
    assert "TXN-1042" in resp.answer
    assert "PARTIAL_MATCH" in resp.answer
    assert "₹500.00" in resp.answer
    assert "TXN-1042" in resp.referenced_transactions

def test_controller_chat_unresolved_amount():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    db = Session()
    
    txn = BankTransactionModel(
        transaction_id="TXN-1001",
        transaction_date="2026-08-15",
        amount=250000.0,
        currency="INR",
        vendor_name="INFOSYS",
        description="Payment",
        payment_method="NEFT"
    )
    db.add(txn)
    
    res = ReconciliationResultModel(
        match_id="M-TXN-1001",
        transaction_id="TXN-1001",
        invoice_id=None,
        status="EXCEPTION",
        confidence_score=0.0,
        matching_stage="STAGE_3_FUZZY",
        evidence={},
        ai_reason="Missing invoice",
        ai_recommendation="Contact vendor"
    )
    db.add(res)
    db.commit()
    
    req = ChatRequest(query="How much money is currently unresolved?")
    resp = process_controller_chat(req, db)
    
    assert "250,000" in resp.answer
