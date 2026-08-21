import io
import csv
import json
from datetime import datetime
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Query, Response
from fastapi.responses import JSONResponse, PlainTextResponse
from sqlalchemy.orm import Session
from sqlalchemy import func, or_

from backend.models.database import (
    get_db, BankTransactionModel, InvoiceModel, LedgerEntryModel,
    ReconciliationResultModel, AuditLogModel, SettingsModel, EvaluationResultModel
)
from backend.models.schemas import (
    BankTransactionSchema, InvoiceSchema, LedgerEntrySchema,
    ReconciliationResultSchema, AuditLogSchema, ReconciliationSettingsSchema,
    ExceptionResolutionRequest, ChatRequest, ChatResponse,
    ReconciliationSummarySchema, EvaluationMetricsSchema, GenerateDataRequest,
    MatchStatus, MatchingStage, ExceptionSeverity, ExceptionCategory,
    EvidenceBreakdown
)
from backend.services.data.data_generator import generate_synthetic_financial_dataset
from backend.services.reconciliation.engine import ReconciliationEngine
from backend.services.ai.controller_chat import process_controller_chat
from backend.services.evaluation.evaluator import evaluate_reconciliation_results

router = APIRouter(prefix="/api")

# 1. Generate Synthetic Data
@router.post("/data/generate")
def generate_data(request: GenerateDataRequest, db: Session = Depends(get_db)):
    txns, invoices, ledgers = generate_synthetic_financial_dataset(
        record_count=request.record_count,
        seed=request.seed
    )
    
    engine = ReconciliationEngine(db)
    if request.auto_run_reconciliation:
        results, eval_metrics = engine.run_reconciliation(txns, invoices, ledgers)
        return {
            "message": f"Successfully generated {len(txns)} synthetic records and completed reconciliation.",
            "record_count": len(txns),
            "match_rate": eval_metrics.match_rate,
            "auto_match_rate": eval_metrics.auto_match_rate,
            "exception_rate": eval_metrics.exception_rate,
            "f1_score": eval_metrics.f1_score,
            "processing_time": eval_metrics.processing_time_seconds
        }
    else:
        engine.save_to_database(txns, invoices, ledgers, [], [], evaluate_reconciliation_results([]))
        return {
            "message": f"Successfully generated {len(txns)} synthetic records.",
            "record_count": len(txns)
        }

# 2. Upload CSV / JSON Data
@router.post("/data/upload")
async def upload_financial_data(
    bank_file: Optional[UploadFile] = File(None),
    invoices_file: Optional[UploadFile] = File(None),
    ledger_file: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db)
):
    txns: List[BankTransactionSchema] = []
    invoices: List[InvoiceSchema] = []
    ledgers: List[LedgerEntrySchema] = []
    
    # Process Bank File
    if bank_file:
        content = (await bank_file.read()).decode("utf-8")
        reader = csv.DictReader(io.StringIO(content))
        for row in reader:
            try:
                txns.append(BankTransactionSchema(
                    transaction_id=row.get("transaction_id") or row.get("id") or f"TXN-{len(txns)+1001}",
                    transaction_date=row.get("transaction_date") or row.get("date") or datetime.now().strftime("%Y-%m-%d"),
                    amount=float(row.get("amount", 0.0)),
                    currency=row.get("currency", "INR"),
                    description=row.get("description", ""),
                    vendor_name=row.get("vendor_name") or row.get("vendor", "Unknown Vendor"),
                    reference_number=row.get("reference_number") or row.get("reference"),
                    payment_method=row.get("payment_method", "NEFT"),
                    account_id=row.get("account_id", "ACC-001")
                ))
            except Exception as e:
                continue
                
    # Process Invoices File
    if invoices_file:
        content = (await invoices_file.read()).decode("utf-8")
        reader = csv.DictReader(io.StringIO(content))
        for row in reader:
            try:
                invoices.append(InvoiceSchema(
                    invoice_id=row.get("invoice_id") or row.get("id") or f"INV-{len(invoices)+2001}",
                    invoice_date=row.get("invoice_date") or row.get("date") or datetime.now().strftime("%Y-%m-%d"),
                    due_date=row.get("due_date"),
                    vendor_name=row.get("vendor_name") or row.get("vendor", "Unknown Vendor"),
                    amount=float(row.get("amount", 0.0)),
                    currency=row.get("currency", "INR"),
                    purchase_order=row.get("purchase_order") or row.get("po"),
                    description=row.get("description", ""),
                    tax_amount=float(row.get("tax_amount", 0.0)),
                    status=row.get("status", "ISSUED")
                ))
            except Exception as e:
                continue
                
    # Process Ledger File
    if ledger_file:
        content = (await ledger_file.read()).decode("utf-8")
        reader = csv.DictReader(io.StringIO(content))
        for row in reader:
            try:
                ledgers.append(LedgerEntrySchema(
                    ledger_id=row.get("ledger_id") or row.get("id") or f"LED-{len(ledgers)+3001}",
                    posting_date=row.get("posting_date") or row.get("date") or datetime.now().strftime("%Y-%m-%d"),
                    account=row.get("account", "2010 - Accounts Payable"),
                    vendor_name=row.get("vendor_name") or row.get("vendor", "Unknown Vendor"),
                    amount=float(row.get("amount", 0.0)),
                    reference=row.get("reference"),
                    description=row.get("description", ""),
                    debit_credit=row.get("debit_credit", "DEBIT"),
                    category=row.get("category", "General Expense")
                ))
            except Exception as e:
                continue
                
    if not txns and not invoices and not ledgers:
        raise HTTPException(status_code=400, detail="No valid records could be parsed from uploaded files.")
        
    engine = ReconciliationEngine(db)
    results, eval_metrics = engine.run_reconciliation(txns, invoices, ledgers)
    return {
        "message": f"Successfully uploaded and reconciled {len(txns)} transactions, {len(invoices)} invoices, and {len(ledgers)} ledger entries.",
        "transactions_count": len(txns),
        "invoices_count": len(invoices),
        "ledger_count": len(ledgers),
        "match_rate": eval_metrics.match_rate
    }

# 3. Run Reconciliation on existing data
@router.post("/reconciliation/run")
def run_reconciliation_pipeline(db: Session = Depends(get_db)):
    txns_db = db.query(BankTransactionModel).all()
    invoices_db = db.query(InvoiceModel).all()
    ledgers_db = db.query(LedgerEntryModel).all()
    
    if not txns_db:
        # Default generate 100 records if empty
        txns, invoices, ledgers = generate_synthetic_financial_dataset(record_count=100, seed=42)
    else:
        txns = [BankTransactionSchema(
            transaction_id=t.transaction_id,
            transaction_date=t.transaction_date,
            amount=t.amount,
            currency=t.currency,
            description=t.description,
            vendor_name=t.vendor_name,
            reference_number=t.reference_number,
            payment_method=t.payment_method,
            account_id=t.account_id,
            raw_data=t.raw_data
        ) for t in txns_db]
        
        invoices = [InvoiceSchema(
            invoice_id=i.invoice_id,
            invoice_date=i.invoice_date,
            due_date=i.due_date,
            vendor_name=i.vendor_name,
            amount=i.amount,
            currency=i.currency,
            purchase_order=i.purchase_order,
            description=i.description,
            tax_amount=i.tax_amount,
            status=i.status
        ) for i in invoices_db]
        
        ledgers = [LedgerEntrySchema(
            ledger_id=l.ledger_id,
            posting_date=l.posting_date,
            account=l.account,
            vendor_name=l.vendor_name,
            amount=l.amount,
            reference=l.reference,
            description=l.description,
            debit_credit=l.debit_credit,
            category=l.category
        ) for l in ledgers_db]
        
    engine = ReconciliationEngine(db)
    results, eval_metrics = engine.run_reconciliation(txns, invoices, ledgers)
    return {
        "message": f"Reconciliation pipeline completed for {len(txns)} records.",
        "metrics": eval_metrics
    }

# 4. Summary / Dashboard KPIs & Charts
@router.get("/reconciliation/summary", response_model=ReconciliationSummarySchema)
def get_reconciliation_summary(db: Session = Depends(get_db)):
    results = db.query(ReconciliationResultModel).all()
    txns = {t.transaction_id: t for t in db.query(BankTransactionModel).all()}
    
    if not results:
        # If DB is empty, run 100-record demo to populate
        engine = ReconciliationEngine(db)
        txns_syn, invs_syn, leds_syn = generate_synthetic_financial_dataset(record_count=100, seed=42)
        engine.run_reconciliation(txns_syn, invs_syn, leds_syn)
        results = db.query(ReconciliationResultModel).all()
        txns = {t.transaction_id: t for t in db.query(BankTransactionModel).all()}
        
    total_records = len(results)
    matched_count = sum(1 for r in results if r.status == "MATCHED")
    partial_count = sum(1 for r in results if r.status == "PARTIAL_MATCH")
    exception_count = sum(1 for r in results if r.status == "EXCEPTION")
    duplicate_count = sum(1 for r in results if r.status == "DUPLICATE")
    missing_count = sum(1 for r in results if r.status == "MISSING_RECORD" or r.exception_category == "MISSING_INVOICE")
    
    match_rate = round(((matched_count + partial_count) / max(1, total_records)) * 100.0, 1)
    auto_match_rate = round((matched_count / max(1, total_records)) * 100.0, 1)
    exception_rate = round((exception_count / max(1, total_records)) * 100.0, 1)
    
    avg_conf = round(sum(r.confidence_score for r in results) / max(1, total_records), 1)
    
    total_val = sum(txns[r.transaction_id].amount for r in results if r.transaction_id in txns)
    reconciled_val = sum(txns[r.transaction_id].amount for r in results if r.transaction_id in txns and r.status == "MATCHED")
    unresolved_val = total_val - reconciled_val
    
    # Status Counts
    status_counts = {}
    for r in results:
        status_counts[r.status] = status_counts.get(r.status, 0) + 1
        
    # Severity Counts
    severity_counts = {"LOW": 0, "MEDIUM": 0, "HIGH": 0, "CRITICAL": 0}
    for r in results:
        if r.severity:
            severity_counts[r.severity] = severity_counts.get(r.severity, 0) + 1
            
    # Category Counts
    category_counts = {}
    for r in results:
        if r.exception_category:
            category_counts[r.exception_category] = category_counts.get(r.exception_category, 0) + 1
            
    # Top Vendors by Discrepancies
    vendor_discrepancies = {}
    for r in results:
        if r.status != "MATCHED" and r.transaction_id in txns:
            v = txns[r.transaction_id].vendor_name
            vendor_discrepancies[v] = vendor_discrepancies.get(v, {"count": 0, "amount": 0.0})
            vendor_discrepancies[v]["count"] += 1
            vendor_discrepancies[v]["amount"] += txns[r.transaction_id].amount
            
    top_vendors = [
        {"vendor": v, "count": data["count"], "amount": round(data["amount"], 2)}
        for v, data in sorted(vendor_discrepancies.items(), key=lambda x: x[1]["count"], reverse=True)[:5]
    ]
    
    eval_res = db.query(EvaluationResultModel).order_by(EvaluationResultModel.id.desc()).first()
    proc_time = eval_res.processing_time_seconds if eval_res else 1.25
    throughput = eval_res.throughput_records_per_sec if eval_res else 80.0
    
    return ReconciliationSummarySchema(
        total_records=total_records,
        matched_count=matched_count,
        partial_match_count=partial_count,
        exception_count=exception_count,
        duplicate_count=duplicate_count,
        missing_count=missing_count,
        match_rate=match_rate,
        auto_match_rate=auto_match_rate,
        exception_rate=exception_rate,
        average_confidence=avg_conf,
        processing_time_seconds=proc_time,
        records_per_second=throughput,
        total_transaction_value=round(total_val, 2),
        total_reconciled_value=round(reconciled_val, 2),
        total_unresolved_value=round(unresolved_val, 2),
        status_counts=status_counts,
        severity_counts=severity_counts,
        category_counts=category_counts,
        top_vendors_by_discrepancy=top_vendors
    )

# 5. Full Reconciliation Results Table
@router.get("/reconciliation/results")
def get_reconciliation_results(
    search: Optional[str] = None,
    status: Optional[str] = None,
    vendor: Optional[str] = None,
    severity: Optional[str] = None,
    stage: Optional[str] = None,
    limit: int = 200,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    query = (
        db.query(ReconciliationResultModel, BankTransactionModel, InvoiceModel, LedgerEntryModel)
        .join(BankTransactionModel, ReconciliationResultModel.transaction_id == BankTransactionModel.transaction_id)
        .outerjoin(InvoiceModel, ReconciliationResultModel.invoice_id == InvoiceModel.invoice_id)
        .outerjoin(LedgerEntryModel, ReconciliationResultModel.ledger_id == LedgerEntryModel.ledger_id)
    )
    
    if status and status != "ALL":
        query = query.filter(ReconciliationResultModel.status == status)
        
    if severity and severity != "ALL":
        query = query.filter(ReconciliationResultModel.severity == severity)
        
    if stage and stage != "ALL":
        query = query.filter(ReconciliationResultModel.matching_stage == stage)
        
    if vendor and vendor != "ALL":
        query = query.filter(BankTransactionModel.vendor_name.ilike(f"%{vendor}%"))
        
    if search:
        s = f"%{search}%"
        query = query.filter(
            or_(
                BankTransactionModel.transaction_id.ilike(s),
                BankTransactionModel.vendor_name.ilike(s),
                BankTransactionModel.description.ilike(s),
                BankTransactionModel.reference_number.ilike(s),
                InvoiceModel.invoice_id.ilike(s),
                InvoiceModel.purchase_order.ilike(s)
            )
        )
        
    total = query.count()
    rows = query.offset(offset).limit(limit).all()
    
    items = []
    for res, txn, inv, led in rows:
        items.append({
            "match_id": res.match_id,
            "transaction_id": res.transaction_id,
            "invoice_id": res.invoice_id,
            "ledger_id": res.ledger_id,
            "status": res.status,
            "confidence_score": res.confidence_score,
            "matching_stage": res.matching_stage,
            "evidence": res.evidence,
            "ai_reason": res.ai_reason,
            "ai_recommendation": res.ai_recommendation,
            "severity": res.severity,
            "exception_category": res.exception_category,
            "is_resolved": res.is_resolved,
            "resolved_by": res.resolved_by,
            "resolved_at": res.resolved_at,
            "bank_transaction": {
                "transaction_id": txn.transaction_id,
                "transaction_date": txn.transaction_date,
                "amount": txn.amount,
                "currency": txn.currency,
                "description": txn.description,
                "vendor_name": txn.vendor_name,
                "reference_number": txn.reference_number,
                "payment_method": txn.payment_method,
                "account_id": txn.account_id
            } if txn else None,
            "matched_invoice": {
                "invoice_id": inv.invoice_id,
                "invoice_date": inv.invoice_date,
                "due_date": inv.due_date,
                "vendor_name": inv.vendor_name,
                "amount": inv.amount,
                "currency": inv.currency,
                "purchase_order": inv.purchase_order,
                "description": inv.description,
                "tax_amount": inv.tax_amount,
                "status": inv.status
            } if inv else None,
            "matched_ledger": {
                "ledger_id": led.ledger_id,
                "posting_date": led.posting_date,
                "account": led.account,
                "vendor_name": led.vendor_name,
                "amount": led.amount,
                "reference": led.reference,
                "description": led.description,
                "debit_credit": led.debit_credit,
                "category": led.category
            } if led else None
        })
        
    return {"total": total, "items": items}

# 6. Single Transaction Detail / Explainable AI Evidence Drawer
@router.get("/reconciliation/transaction/{txn_id}")
def get_transaction_detail(txn_id: str, db: Session = Depends(get_db)):
    res = db.query(ReconciliationResultModel).filter(ReconciliationResultModel.transaction_id == txn_id).first()
    txn = db.query(BankTransactionModel).filter(BankTransactionModel.transaction_id == txn_id).first()
    
    if not res or not txn:
        raise HTTPException(status_code=404, detail="Transaction not found")
        
    inv = db.query(InvoiceModel).filter(InvoiceModel.invoice_id == res.invoice_id).first() if res.invoice_id else None
    led = db.query(LedgerEntryModel).filter(LedgerEntryModel.ledger_id == res.ledger_id).first() if res.ledger_id else None
    
    # Available candidate invoices for manual override selection
    candidate_invoices = (
        db.query(InvoiceModel)
        .order_by(InvoiceModel.invoice_date.desc())
        .limit(20)
        .all()
    )
    
    return {
        "match_id": res.match_id,
        "transaction_id": res.transaction_id,
        "invoice_id": res.invoice_id,
        "ledger_id": res.ledger_id,
        "status": res.status,
        "confidence_score": res.confidence_score,
        "matching_stage": res.matching_stage,
        "evidence": res.evidence,
        "ai_reason": res.ai_reason,
        "ai_recommendation": res.ai_recommendation,
        "severity": res.severity,
        "exception_category": res.exception_category,
        "is_resolved": res.is_resolved,
        "resolved_by": res.resolved_by,
        "resolved_at": res.resolved_at,
        "resolution_notes": res.resolution_notes,
        "ground_truth_invoice_id": res.ground_truth_invoice_id,
        "ground_truth_status": res.ground_truth_status,
        "is_correct_match": res.is_correct_match,
        "bank_transaction": txn,
        "matched_invoice": inv,
        "matched_ledger": led,
        "candidate_invoices": [
            {
                "invoice_id": ci.invoice_id,
                "vendor_name": ci.vendor_name,
                "amount": ci.amount,
                "invoice_date": ci.invoice_date,
                "description": ci.description
            } for ci in candidate_invoices
        ]
    }

# 7. Exception Queue
@router.get("/exceptions")
def get_exceptions_queue(
    severity: Optional[str] = None,
    category: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = (
        db.query(ReconciliationResultModel, BankTransactionModel, InvoiceModel)
        .join(BankTransactionModel, ReconciliationResultModel.transaction_id == BankTransactionModel.transaction_id)
        .outerjoin(InvoiceModel, ReconciliationResultModel.invoice_id == InvoiceModel.invoice_id)
        .filter(ReconciliationResultModel.status.in_(["EXCEPTION", "PARTIAL_MATCH", "DUPLICATE"]))
    )
    
    if severity and severity != "ALL":
        query = query.filter(ReconciliationResultModel.severity == severity)
        
    if category and category != "ALL":
        query = query.filter(ReconciliationResultModel.exception_category == category)
        
    rows = query.order_by(BankTransactionModel.amount.desc()).all()
    
    items = []
    for res, txn, inv in rows:
        items.append({
            "match_id": res.match_id,
            "transaction_id": res.transaction_id,
            "invoice_id": res.invoice_id,
            "status": res.status,
            "confidence_score": res.confidence_score,
            "severity": res.severity,
            "exception_category": res.exception_category,
            "ai_reason": res.ai_reason,
            "ai_recommendation": res.ai_recommendation,
            "is_resolved": res.is_resolved,
            "evidence": res.evidence,
            "bank_transaction": txn,
            "matched_invoice": inv
        })
    return {"total": len(items), "items": items}

# 8. Human Review / Override Action
@router.post("/exceptions/{txn_id}/resolve")
def resolve_exception(
    txn_id: str,
    request: ExceptionResolutionRequest,
    db: Session = Depends(get_db)
):
    res = db.query(ReconciliationResultModel).filter(ReconciliationResultModel.transaction_id == txn_id).first()
    txn = db.query(BankTransactionModel).filter(BankTransactionModel.transaction_id == txn_id).first()
    
    if not res:
        raise HTTPException(status_code=404, detail="Exception record not found")
        
    prev_status = res.status
    action = request.action.upper()
    now_str = datetime.utcnow().isoformat()
    
    if action == "APPROVE":
        res.status = MatchStatus.MATCHED.value
        res.is_resolved = True
        res.resolved_by = request.reviewer_name
        res.resolved_at = now_str
        res.resolution_notes = request.notes
        res.matching_stage = MatchingStage.HUMAN_OVERRIDE.value
        res.confidence_score = 100.0
        reason_msg = f"Human Reviewer ({request.reviewer_name}) approved match with invoice {res.invoice_id}. Notes: {request.notes}"
    elif action == "REJECT":
        res.status = MatchStatus.EXCEPTION.value
        res.invoice_id = None
        res.is_resolved = True
        res.resolved_by = request.reviewer_name
        res.resolved_at = now_str
        res.resolution_notes = request.notes
        res.matching_stage = MatchingStage.HUMAN_OVERRIDE.value
        res.confidence_score = 0.0
        reason_msg = f"Human Reviewer ({request.reviewer_name}) rejected candidate match. Marked as Unmatched Exception."
    elif action == "MARK_DUPLICATE":
        res.status = MatchStatus.DUPLICATE.value
        res.is_resolved = True
        res.resolved_by = request.reviewer_name
        res.resolved_at = now_str
        res.resolution_notes = request.notes
        res.matching_stage = MatchingStage.HUMAN_OVERRIDE.value
        reason_msg = f"Human Reviewer ({request.reviewer_name}) marked transaction as duplicate."
    elif action == "OVERRIDE_MATCH" and request.invoice_id:
        res.invoice_id = request.invoice_id
        res.status = MatchStatus.MATCHED.value
        res.is_resolved = True
        res.resolved_by = request.reviewer_name
        res.resolved_at = now_str
        res.resolution_notes = request.notes
        res.matching_stage = MatchingStage.HUMAN_OVERRIDE.value
        res.confidence_score = 100.0
        reason_msg = f"Human Reviewer manually assigned invoice {request.invoice_id} to transaction {txn_id}."
    else:
        res.status = MatchStatus.EXCEPTION.value
        res.is_resolved = True
        res.resolved_by = request.reviewer_name
        res.resolved_at = now_str
        res.resolution_notes = request.notes
        reason_msg = f"Exception updated: {request.notes}"
        
    db.add(AuditLogModel(
        transaction_id=txn_id,
        invoice_id=res.invoice_id,
        action_type=f"HUMAN_{action}",
        actor="HUMAN_REVIEWER",
        matching_method="Human-in-the-Loop Override",
        confidence=res.confidence_score,
        decision=res.status,
        reason=reason_msg,
        previous_status=prev_status,
        new_status=res.status
    ))
    
    db.commit()
    
    return {
        "message": f"Successfully updated transaction {txn_id} to {res.status}.",
        "new_status": res.status,
        "is_resolved": res.is_resolved
    }

# 9. Evaluation Metrics
@router.get("/evaluation")
def get_evaluation_metrics(db: Session = Depends(get_db)):
    eval_res = db.query(EvaluationResultModel).order_by(EvaluationResultModel.id.desc()).first()
    if not eval_res:
        # Compute live
        results = db.query(ReconciliationResultModel).all()
        eval_schema = evaluate_reconciliation_results(results)
        return eval_schema
    return eval_res.metrics_json or {
        "precision": eval_res.precision,
        "recall": eval_res.recall,
        "f1_score": eval_res.f1_score,
        "accuracy": eval_res.accuracy,
        "match_rate": eval_res.match_rate,
        "auto_match_rate": eval_res.auto_match_rate,
        "exception_rate": eval_res.exception_rate,
        "true_positives": eval_res.true_positives,
        "false_positives": eval_res.false_positives,
        "false_negatives": eval_res.false_negatives,
        "true_negatives": eval_res.true_negatives,
        "total_records": eval_res.dataset_size,
        "average_confidence": eval_res.average_confidence,
        "processing_time_seconds": eval_res.processing_time_seconds,
        "throughput_records_per_sec": eval_res.throughput_records_per_sec,
        "total_transaction_value": eval_res.total_transaction_value,
        "total_reconciled_value": eval_res.total_reconciled_value,
        "total_unresolved_value": eval_res.total_unresolved_value
    }

# 10. Audit Trail
@router.get("/audit")
def get_audit_trail(limit: int = 100, db: Session = Depends(get_db)):
    logs = db.query(AuditLogModel).order_by(AuditLogModel.id.desc()).limit(limit).all()
    return logs

# 11. Finance Controller AI Chat
@router.post("/chat", response_model=ChatResponse)
def finance_controller_chat(request: ChatRequest, db: Session = Depends(get_db)):
    return process_controller_chat(request, db)

# 12. Settings
@router.get("/settings", response_model=ReconciliationSettingsSchema)
def get_settings(db: Session = Depends(get_db)):
    s = db.query(SettingsModel).filter(SettingsModel.id == 1).first()
    if not s:
        return ReconciliationSettingsSchema()
    return ReconciliationSettingsSchema(
        auto_match_threshold=s.auto_match_threshold,
        partial_match_threshold=s.partial_match_threshold,
        amount_tolerance_percent=s.amount_tolerance_percent,
        amount_tolerance_abs=s.amount_tolerance_abs,
        date_tolerance_days=s.date_tolerance_days,
        enable_llm_reasoning=s.enable_llm_reasoning,
        vendor_weight=s.vendor_weight,
        amount_weight=s.amount_weight,
        date_weight=s.date_weight,
        reference_weight=s.reference_weight,
        description_weight=s.description_weight
    )

@router.put("/settings", response_model=ReconciliationSettingsSchema)
def update_settings(settings: ReconciliationSettingsSchema, db: Session = Depends(get_db)):
    s = db.query(SettingsModel).filter(SettingsModel.id == 1).first()
    if not s:
        s = SettingsModel(id=1)
        db.add(s)
        
    s.auto_match_threshold = settings.auto_match_threshold
    s.partial_match_threshold = settings.partial_match_threshold
    s.amount_tolerance_percent = settings.amount_tolerance_percent
    s.amount_tolerance_abs = settings.amount_tolerance_abs
    s.date_tolerance_days = settings.date_tolerance_days
    s.enable_llm_reasoning = settings.enable_llm_reasoning
    s.vendor_weight = settings.vendor_weight
    s.amount_weight = settings.amount_weight
    s.date_weight = settings.date_weight
    s.reference_weight = settings.reference_weight
    s.description_weight = settings.description_weight
    
    db.commit()
    return settings

# 13. Download Report (Markdown or JSON)
@router.get("/report/download")
def download_reconciliation_report(format: str = "markdown", db: Session = Depends(get_db)):
    eval_res = db.query(EvaluationResultModel).order_by(EvaluationResultModel.id.desc()).first()
    results = db.query(ReconciliationResultModel).all()
    txns = {t.transaction_id: t for t in db.query(BankTransactionModel).all()}
    
    if not eval_res:
        raise HTTPException(status_code=400, detail="No reconciliation execution found to generate report.")
        
    total_recs = len(results)
    matched_count = sum(1 for r in results if r.status == "MATCHED")
    partial_count = sum(1 for r in results if r.status == "PARTIAL_MATCH")
    exception_count = sum(1 for r in results if r.status == "EXCEPTION")
    duplicate_count = sum(1 for r in results if r.status == "DUPLICATE")
    
    if format.lower() == "json":
        report_data = {
            "title": "ReconAI Financial Reconciliation Executive Report",
            "timestamp": datetime.utcnow().isoformat(),
            "summary": {
                "dataset_size": total_recs,
                "processing_time_seconds": eval_res.processing_time_seconds,
                "throughput_records_per_sec": eval_res.throughput_records_per_sec,
                "match_rate_percent": eval_res.match_rate,
                "auto_match_count": matched_count,
                "partial_match_count": partial_count,
                "exception_count": exception_count,
                "duplicate_count": duplicate_count,
                "precision_percent": eval_res.precision,
                "recall_percent": eval_res.recall,
                "f1_score_percent": eval_res.f1_score,
                "total_transaction_value": eval_res.total_transaction_value,
                "total_reconciled_value": eval_res.total_reconciled_value,
                "total_unresolved_value": eval_res.total_unresolved_value
            }
        }
        return JSONResponse(content=report_data)
        
    md_content = f"""# ReconAI — Financial Reconciliation Executive Report
*Generated on: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}*

---

## 1. Executive Summary & KPIs
- **Batch Dataset:** {total_recs} records processed
- **Reconciliation Processing Time:** {eval_res.processing_time_seconds:.2f} seconds ({eval_res.throughput_records_per_sec} records/sec)
- **Overall Match Rate:** **{eval_res.match_rate:.1f}%**
- **Auto-Reconciled:** {matched_count} records ({eval_res.auto_match_rate:.1f}%)
- **Partial Matches (Review Queue):** {partial_count} records
- **Exceptions (Unmatched):** {exception_count} records
- **Duplicate Debits Flagged:** {duplicate_count} records

## 2. Capital & Value Breakdown
- **Total Processed Capital:** ₹{eval_res.total_transaction_value:,.2f}
- **Successfully Reconciled Capital:** ₹{eval_res.total_reconciled_value:,.2f}
- **Unresolved Exposure Capital:** ₹{eval_res.total_unresolved_value:,.2f}

## 3. Measured Accuracy Against Ground Truth
- **Precision:** **{eval_res.precision:.1f}%**
- **Recall:** **{eval_res.recall:.1f}%**
- **F1 Score:** **{eval_res.f1_score:.1f}%**
- **Overall Accuracy:** **{eval_res.accuracy:.1f}%**
- **Average Confidence:** {eval_res.average_confidence:.1f}%

## 4. Top Discrepancy Drivers
1. **Amount Mismatches:** TDS 2%/10% deductions, bank transfer fees, rounding variations.
2. **Missing Invoices:** Bank payments made without ERP purchase order ingestion.
3. **Date Lag:** Transit settlement delays between invoice creation and clearing.
4. **Duplicate Debits:** Repeated charges flagged to prevent double supplier payouts.

---
*Report certified by ReconAI Automated Finance Reconciliation Engine.*
"""
    return PlainTextResponse(
        content=md_content,
        headers={"Content-Disposition": f"attachment; filename=recon_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"}
    )
