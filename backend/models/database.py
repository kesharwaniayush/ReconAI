import os
from datetime import datetime
from sqlalchemy import create_engine, Column, String, Float, Integer, Boolean, DateTime, Text, JSON, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

DB_PATH = os.getenv('DB_PATH', 'recon_ai.db')
DATABASE_URL = f'sqlite:///{DB_PATH}'

engine = create_engine(DATABASE_URL, connect_args={'check_same_thread': False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class BankTransactionModel(Base):
    __tablename__ = 'bank_transactions'
    
    transaction_id = Column(String, primary_key=True, index=True)
    transaction_date = Column(String, index=True)
    amount = Column(Float, nullable=False)
    currency = Column(String, default='INR')
    description = Column(String, nullable=False)
    vendor_name = Column(String, index=True)
    reference_number = Column(String, nullable=True, index=True)
    payment_method = Column(String, default='NEFT')
    account_id = Column(String, default='ACC-001')
    raw_data = Column(JSON, nullable=True)

class InvoiceModel(Base):
    __tablename__ = 'invoices'
    
    invoice_id = Column(String, primary_key=True, index=True)
    invoice_date = Column(String, index=True)
    due_date = Column(String, nullable=True)
    vendor_name = Column(String, index=True)
    amount = Column(Float, nullable=False)
    currency = Column(String, default='INR')
    purchase_order = Column(String, nullable=True, index=True)
    description = Column(String, nullable=False)
    tax_amount = Column(Float, default=0.0)
    status = Column(String, default='ISSUED')

class LedgerEntryModel(Base):
    __tablename__ = 'ledger_entries'
    
    ledger_id = Column(String, primary_key=True, index=True)
    posting_date = Column(String, index=True)
    account = Column(String, nullable=False)
    vendor_name = Column(String, index=True)
    amount = Column(Float, nullable=False)
    reference = Column(String, nullable=True, index=True)
    description = Column(String, nullable=False)
    debit_credit = Column(String, default='DEBIT')
    category = Column(String, default='Operational Expense')

class ReconciliationResultModel(Base):
    __tablename__ = 'reconciliation_results'
    
    match_id = Column(String, primary_key=True, index=True)
    transaction_id = Column(String, ForeignKey('bank_transactions.transaction_id'), unique=True, index=True)
    invoice_id = Column(String, ForeignKey('invoices.invoice_id'), nullable=True, index=True)
    ledger_id = Column(String, ForeignKey('ledger_entries.ledger_id'), nullable=True, index=True)
    
    status = Column(String, index=True) # MATCHED, PARTIAL_MATCH, EXCEPTION, DUPLICATE, MISSING_RECORD
    confidence_score = Column(Float, default=0.0)
    matching_stage = Column(String)
    evidence = Column(JSON, nullable=False) # EvidenceBreakdown dict
    ai_reason = Column(Text, nullable=False)
    ai_recommendation = Column(Text, nullable=False)
    severity = Column(String, nullable=True, index=True) # LOW, MEDIUM, HIGH, CRITICAL
    exception_category = Column(String, nullable=True, index=True)
    
    is_resolved = Column(Boolean, default=False)
    resolved_by = Column(String, nullable=True)
    resolved_at = Column(String, nullable=True)
    resolution_notes = Column(Text, nullable=True)
    
    ground_truth_invoice_id = Column(String, nullable=True)
    ground_truth_ledger_id = Column(String, nullable=True)
    ground_truth_status = Column(String, nullable=True)
    is_correct_match = Column(Boolean, nullable=True)

class AuditLogModel(Base):
    __tablename__ = 'audit_logs'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(String, default=lambda: datetime.utcnow().isoformat())
    transaction_id = Column(String, index=True)
    invoice_id = Column(String, nullable=True)
    action_type = Column(String, nullable=False)
    actor = Column(String, default='SYSTEM_AI')
    matching_method = Column(String, nullable=False)
    confidence = Column(Float, default=0.0)
    decision = Column(String, nullable=False)
    reason = Column(Text, nullable=False)
    previous_status = Column(String, nullable=True)
    new_status = Column(String, nullable=False)

class SettingsModel(Base):
    __tablename__ = 'reconciliation_settings'
    
    id = Column(Integer, primary_key=True, default=1)
    auto_match_threshold = Column(Float, default=90.0)
    partial_match_threshold = Column(Float, default=75.0)
    amount_tolerance_percent = Column(Float, default=1.0)
    amount_tolerance_abs = Column(Float, default=100.0)
    date_tolerance_days = Column(Integer, default=5)
    enable_llm_reasoning = Column(Boolean, default=True)
    vendor_weight = Column(Float, default=0.35)
    amount_weight = Column(Float, default=0.30)
    date_weight = Column(Float, default=0.15)
    reference_weight = Column(Float, default=0.10)
    description_weight = Column(Float, default=0.10)

class EvaluationResultModel(Base):
    __tablename__ = 'evaluation_results'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(String, default=lambda: datetime.utcnow().isoformat())
    dataset_size = Column(Integer)
    true_positives = Column(Integer)
    false_positives = Column(Integer)
    false_negatives = Column(Integer)
    true_negatives = Column(Integer)
    precision = Column(Float)
    recall = Column(Float)
    f1_score = Column(Float)
    accuracy = Column(Float)
    match_rate = Column(Float)
    auto_match_rate = Column(Float)
    exception_rate = Column(Float)
    average_confidence = Column(Float)
    processing_time_seconds = Column(Float)
    throughput_records_per_sec = Column(Float)
    total_transaction_value = Column(Float)
    total_reconciled_value = Column(Float)
    total_unresolved_value = Column(Float)
    metrics_json = Column(JSON)

def init_db():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    settings = db.query(SettingsModel).filter(SettingsModel.id == 1).first()
    if not settings:
        default_settings = SettingsModel(id=1)
        db.add(default_settings)
        db.commit()
    db.close()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def reset_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    init_db()
