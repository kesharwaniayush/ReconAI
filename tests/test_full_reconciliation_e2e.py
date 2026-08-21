import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from backend.models.database import Base, SettingsModel, ReconciliationResultModel, BankTransactionModel, AuditLogModel
from backend.services.data.data_generator import generate_synthetic_financial_dataset
from backend.services.reconciliation.engine import ReconciliationEngine

def test_full_reconciliation_100_records():
    engine_db = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine_db)
    Session = sessionmaker(bind=engine_db)
    db = Session()
    db.add(SettingsModel(id=1))
    db.commit()
    
    # 1. Generate 100 synthetic financial records
    txns, invoices, ledgers = generate_synthetic_financial_dataset(record_count=100, seed=42)
    assert len(txns) == 100
    assert len(invoices) >= 90
    assert len(ledgers) >= 90
    
    # 2. Run Reconciliation Engine
    engine = ReconciliationEngine(db)
    results, eval_metrics = engine.run_reconciliation(txns, invoices, ledgers)
    
    # 3. Assertions on results
    assert len(results) == 100
    assert eval_metrics.total_records == 100
    assert eval_metrics.match_rate >= 80.0 # High measurable accuracy
    assert eval_metrics.precision >= 85.0
    assert eval_metrics.recall >= 85.0
    assert eval_metrics.f1_score >= 85.0
    assert eval_metrics.processing_time_seconds > 0
    assert eval_metrics.throughput_records_per_sec > 0
    
    # 4. Verify Exception handling
    exceptions = [r for r in results if r.status in ["EXCEPTION", "PARTIAL_MATCH", "DUPLICATE"]]
    assert len(exceptions) > 0, "Reconciliation must identify exceptions and difficult edge cases"
    
    for exc in exceptions:
        assert exc.ai_reason is not None and len(exc.ai_reason) > 5
        assert exc.ai_recommendation is not None
        assert exc.evidence is not None
        
    # 5. Verify database persistence
    saved_results_count = db.query(ReconciliationResultModel).count()
    assert saved_results_count == 100
    
    saved_logs_count = db.query(AuditLogModel).count()
    assert saved_logs_count == 100
