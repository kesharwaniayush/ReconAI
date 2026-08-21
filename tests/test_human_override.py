import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from backend.models.database import Base, SettingsModel, ReconciliationResultModel, BankTransactionModel, AuditLogModel
from backend.models.schemas import ExceptionResolutionRequest
from backend.api.routes import resolve_exception

def test_human_override_action():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    db = Session()
    db.add(SettingsModel(id=1))
    
    txn = BankTransactionModel(
        transaction_id="TXN-OVERRIDE-1",
        transaction_date="2026-08-10",
        amount=50000.0,
        vendor_name="ACME CORP",
        description="Payment"
    )
    db.add(txn)
    
    res = ReconciliationResultModel(
        match_id="M-TXN-OVERRIDE-1",
        transaction_id="TXN-OVERRIDE-1",
        invoice_id="INV-99",
        status="PARTIAL_MATCH",
        confidence_score=78.0,
        matching_stage="STAGE_3_FUZZY",
        evidence={},
        ai_reason="Amount mismatch ₹500",
        ai_recommendation="Human review required"
    )
    db.add(res)
    db.commit()
    
    # Human approves match
    req = ExceptionResolutionRequest(action="APPROVE", notes="Verified TDS deduction of ₹500")
    response = resolve_exception("TXN-OVERRIDE-1", req, db)
    
    assert response["new_status"] == "MATCHED"
    assert response["is_resolved"] is True
    
    # Verify Audit log was created
    audit = db.query(AuditLogModel).filter(AuditLogModel.transaction_id == "TXN-OVERRIDE-1").first()
    assert audit is not None
    assert audit.actor == "HUMAN_REVIEWER"
    assert "HUMAN_APPROVE" in audit.action_type
