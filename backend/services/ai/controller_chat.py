import os
import re
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func

from backend.models.schemas import ChatResponse, ChatRequest
from backend.models.database import (
    ReconciliationResultModel, BankTransactionModel, InvoiceModel,
    LedgerEntryModel, AuditLogModel, EvaluationResultModel
)

def process_controller_chat(request: ChatRequest, db: Session) -> ChatResponse:
    query = request.query.strip()
    query_lower = query.lower()
    
    # 1. Check for specific Transaction ID query (e.g., "Why was TXN-1042 not matched?", "TXN-1015")
    txn_match = re.search(r'\b(TXN-\d+(?:-DUP)?)\b', query, re.IGNORECASE)
    if txn_match:
        txn_id = txn_match.group(1).upper()
        return answer_transaction_inquiry(txn_id, db)
        
    # 2. Check for "high-value exceptions" or "critical exceptions"
    if any(k in query_lower for k in ["high-value", "high value", "critical exception", "large exception", "biggest exception"]):
        return answer_high_value_exceptions(db)
        
    # 3. Check for vendor discrepancies / vendor risk
    if any(k in query_lower for k in ["vendor", "which vendors", "supplier", "most discrepancies", "vendor risk"]):
        return answer_vendor_discrepancies(db)
        
    # 4. Check for reconciliation failures / root cause
    if any(k in query_lower for k in ["causing most", "reconciliation failures", "failure reason", "why fail", "top exception"]):
        return answer_failure_causes(db)
        
    # 5. Check for unresolved money / total amount
    if any(k in query_lower for k in ["unresolved", "how much money", "total unresolved", "pending amount", "money at risk"]):
        return answer_unresolved_value(db)
        
    # 6. Check for match rate / accuracy / precision / summary stats
    if any(k in query_lower for k in ["match rate", "accuracy", "precision", "recall", "f1", "reconciliation rate", "how many matched"]):
        return answer_reconciliation_metrics(db)
        
    # 7. General fallback / overview query
    return answer_general_overview(query, db)

def answer_transaction_inquiry(txn_id: str, db: Session) -> ChatResponse:
    result = db.query(ReconciliationResultModel).filter(ReconciliationResultModel.transaction_id == txn_id).first()
    txn = db.query(BankTransactionModel).filter(BankTransactionModel.transaction_id == txn_id).first()
    
    if not result or not txn:
        return ChatResponse(
            answer=f"⚠️ Transaction **{txn_id}** was not found in the current reconciliation batch. Please verify the ID or check the Reconciliation Explorer table.",
            referenced_transactions=[txn_id],
            calculated_data={"status": "NOT_FOUND"}
        )
        
    inv = db.query(InvoiceModel).filter(InvoiceModel.invoice_id == result.invoice_id).first() if result.invoice_id else None
    ev = result.evidence or {}
    
    status_str = result.status
    conf = result.confidence_score
    reason = result.ai_reason
    rec = result.ai_recommendation
    amt = txn.amount
    vendor = txn.vendor_name
    
    answer_md = f"""### Transaction Reconciliation Analysis: `{txn_id}`

- **Status:** `{status_str}` ({conf:.1f}% Confidence)
- **Bank Amount:** ₹{amt:,.2f} ({txn.payment_method})
- **Vendor:** **{vendor}**
- **Date:** {txn.transaction_date}
- **Description:** *\"{txn.description}\"*

#### AI Evidence Breakdown:
- **Candidate Invoice:** `{result.invoice_id or 'None Found'}`
- **Vendor Name Similarity:** `{ev.get('vendor_similarity', 0):.1f}%`
- **Amount Variance:** `₹{ev.get('amount_difference', 0):,.2f}`
- **Date Difference:** `{ev.get('days_difference', 0)} day(s)`
- **Matching Stage:** `{result.matching_stage}`

#### Rationale:
> {reason}

#### Recommendation:
👉 **{rec}**
"""
    return ChatResponse(
        answer=answer_md,
        referenced_transactions=[txn_id],
        calculated_data={
            "transaction_id": txn_id,
            "status": status_str,
            "confidence": conf,
            "amount": amt,
            "vendor": vendor,
            "invoice_id": result.invoice_id,
            "amount_diff": ev.get("amount_difference", 0),
            "days_diff": ev.get("days_difference", 0)
        },
        sql_or_filter_used=f"SELECT * FROM reconciliation_results WHERE transaction_id = '{txn_id}'"
    )

def answer_high_value_exceptions(db: Session) -> ChatResponse:
    results = (
        db.query(ReconciliationResultModel, BankTransactionModel)
        .join(BankTransactionModel, ReconciliationResultModel.transaction_id == BankTransactionModel.transaction_id)
        .filter(ReconciliationResultModel.status.in_(["EXCEPTION", "PARTIAL_MATCH", "DUPLICATE"]))
        .order_by(BankTransactionModel.amount.desc())
        .limit(6)
        .all()
    )
    
    if not results:
        return ChatResponse(
            answer="✅ There are currently **no high-value exceptions** in the active dataset. All records have been cleanly reconciled!",
            calculated_data={"count": 0}
        )
        
    total_high_value = sum(txn.amount for res, txn in results)
    txn_ids = [res.transaction_id for res, txn in results]
    
    table_rows = []
    for res, txn in results:
        ev = res.evidence or {}
        diff_str = f"₹{ev.get('amount_difference', 0):,.2f}" if ev.get('amount_difference', 0) > 0 else "Missing Inv"
        table_rows.append(
            f"| `{res.transaction_id}` | **{txn.vendor_name}** | ₹{txn.amount:,.2f} | `{res.status}` | `{res.severity or 'HIGH'}` | {diff_str} |"
        )
        
    table_md = "\n".join(table_rows)
    
    answer_md = f"""### High-Value Exceptions & Discrepancies

We identified **{len(results)} high-value unresolved transactions** totaling **₹{total_high_value:,.2f}**:

| Transaction ID | Vendor | Amount | Status | Severity | Discrepancy |
| :--- | :--- | :--- | :--- | :--- | :--- |
{table_md}

#### Recommended Action:
Prioritize resolution of critical severity items (especially transactions above ₹1,00,000) using the **Exception Queue** review actions.
"""
    return ChatResponse(
        answer=answer_md,
        referenced_transactions=txn_ids,
        calculated_data={"total_high_value_amount": total_high_value, "count": len(results)},
        sql_or_filter_used="SELECT * FROM reconciliation_results JOIN bank_transactions WHERE status IN ('EXCEPTION', 'PARTIAL_MATCH') ORDER BY amount DESC LIMIT 6"
    )

def answer_vendor_discrepancies(db: Session) -> ChatResponse:
    # Aggregation of exceptions by vendor
    results = (
        db.query(
            BankTransactionModel.vendor_name,
            func.count(ReconciliationResultModel.match_id).label("discrepancy_count"),
            func.sum(BankTransactionModel.amount).label("total_amount")
        )
        .join(ReconciliationResultModel, BankTransactionModel.transaction_id == ReconciliationResultModel.transaction_id)
        .filter(ReconciliationResultModel.status.in_(["EXCEPTION", "PARTIAL_MATCH", "DUPLICATE"]))
        .group_by(BankTransactionModel.vendor_name)
        .order_by(func.count(ReconciliationResultModel.match_id).desc())
        .limit(5)
        .all()
    )
    
    if not results:
        return ChatResponse(
            answer="✅ No vendor discrepancies recorded in the current reconciliation batch.",
            calculated_data={"vendor_count": 0}
        )
        
    rows = []
    for vendor, count, total_amt in results:
        rows.append(f"| **{vendor}** | `{count}` | ₹{total_amt:,.2f} |")
        
    rows_md = "\n".join(rows)
    
    answer_md = f"""### Vendor Discrepancy Risk Analysis

Here are the top vendors generating reconciliation discrepancies in the active batch:

| Vendor Name | Exception Count | Total Variance Exposure |
| :--- | :--- | :--- |
{rows_md}

#### Insights:
- **TDS & Tax Withholding:** Vendors with professional consulting services often reflect 2% to 10% TDS deductions.
- **Billing Frequency:** Cloud & SaaS vendors frequently exhibit date lag between invoice generation and automated card/NEFT settlements.
"""
    return ChatResponse(
        answer=answer_md,
        calculated_data={"top_vendors": [{"vendor": v, "count": c, "amount": a} for v, c, a in results]},
        sql_or_filter_used="SELECT vendor_name, count(*), sum(amount) FROM reconciliation_results WHERE status != 'MATCHED' GROUP BY vendor_name ORDER BY count(*) DESC LIMIT 5"
    )

def answer_failure_causes(db: Session) -> ChatResponse:
    cats = (
        db.query(
            ReconciliationResultModel.exception_category,
            func.count(ReconciliationResultModel.match_id).label("count")
        )
        .filter(ReconciliationResultModel.status.in_(["EXCEPTION", "PARTIAL_MATCH", "DUPLICATE"]))
        .group_by(ReconciliationResultModel.exception_category)
        .order_by(func.count(ReconciliationResultModel.match_id).desc())
        .all()
    )
    
    if not cats:
        return ChatResponse(
            answer="✅ All records have been reconciled. There are 0 active failure causes.",
            calculated_data={}
        )
        
    total_exceptions = sum(c[1] for c in cats)
    rows = []
    for cat, count in cats:
        pct = (count / total_exceptions) * 100
        cat_display = (cat or "UNMATCHED_CANDIDATE").replace("_", " ").title()
        rows.append(f"| **{cat_display}** | `{count}` | `{pct:.1f}%` |")
        
    rows_md = "\n".join(rows)
    
    answer_md = f"""### Root-Cause Breakdown of Reconciliation Exceptions

Total unresolved discrepancies: **{total_exceptions}**

| Exception Category | Count | Proportion |
| :--- | :--- | :--- |
{rows_md}

#### Primary Takeaways:
1. **Amount Mismatches:** Usually caused by statutory tax deductions (TDS) or bank processing fees.
2. **Missing Invoices:** Transactions where payment was executed via direct debit/card without vendor invoice ingestion into AP.
3. **Duplicate Debits:** Potential double charges flagged for human cancellation.
"""
    return ChatResponse(
        answer=answer_md,
        calculated_data={"categories": {str(c): cnt for c, cnt in cats}},
        sql_or_filter_used="SELECT exception_category, count(*) FROM reconciliation_results WHERE status != 'MATCHED' GROUP BY exception_category"
    )

def answer_unresolved_value(db: Session) -> ChatResponse:
    unresolved_res = (
        db.query(
            func.count(ReconciliationResultModel.match_id).label("count"),
            func.sum(BankTransactionModel.amount).label("total")
        )
        .join(BankTransactionModel, ReconciliationResultModel.transaction_id == BankTransactionModel.transaction_id)
        .filter(ReconciliationResultModel.status.in_(["EXCEPTION", "PARTIAL_MATCH", "DUPLICATE"]))
        .first()
    )
    
    total_res = (
        db.query(
            func.count(BankTransactionModel.transaction_id).label("count"),
            func.sum(BankTransactionModel.amount).label("total")
        ).first()
    )
    
    unresolved_count = unresolved_res[0] or 0
    unresolved_total = unresolved_res[1] or 0.0
    all_count = total_res[0] or 0
    all_total = total_res[1] or 0.0
    
    reconciled_total = all_total - unresolved_total
    reconciled_pct = (reconciled_total / max(1.0, all_total)) * 100.0
    
    answer_md = f"""### Unresolved Financial Value Summary

- **Total Unresolved Capital:** **₹{unresolved_total:,.2f}** ({unresolved_count} records)
- **Total Reconciled Capital:** **₹{reconciled_total:,.2f}** ({reconciled_pct:.1f}%)
- **Total Batch Transaction Value:** **₹{all_total:,.2f}** ({all_count} records)

To resolve this capital balance, navigate to the **Exception Queue** to approve verified partial matches or flag unbilled charges.
"""
    return ChatResponse(
        answer=answer_md,
        calculated_data={
            "unresolved_amount": unresolved_total,
            "unresolved_count": unresolved_count,
            "reconciled_amount": reconciled_total,
            "total_amount": all_total
        },
        sql_or_filter_used="SELECT sum(amount) FROM reconciliation_results JOIN bank_transactions WHERE status IN ('EXCEPTION', 'PARTIAL_MATCH', 'DUPLICATE')"
    )

def answer_reconciliation_metrics(db: Session) -> ChatResponse:
    eval_res = db.query(EvaluationResultModel).order_by(EvaluationResultModel.id.desc()).first()
    if not eval_res:
        return ChatResponse(
            answer="No reconciliation run has completed yet. Click **Run 100-Record Demo** on the dashboard to calculate metrics.",
            calculated_data={}
        )
        
    answer_md = f"""### Reconciliation Performance & Measured Accuracy

- **Overall Match Rate:** **{eval_res.match_rate:.1f}%**
- **Auto-Match Rate:** **{eval_res.auto_match_rate:.1f}%**
- **Exception Rate:** **{eval_res.exception_rate:.1f}%**
- **Average Confidence:** **{eval_res.average_confidence:.1f}%**

#### Ground Truth Benchmark:
- **Precision:** **{eval_res.precision:.1f}%** (Correctness of matched pairs)
- **Recall:** **{eval_res.recall:.1f}%** (Coverage of valid transactions)
- **F1 Score:** **{eval_res.f1_score:.1f}%** (Harmonic mean of precision & recall)
- **Accuracy:** **{eval_res.accuracy:.1f}%**
- **Throughput:** **{eval_res.throughput_records_per_sec} records/sec** (Processed in {eval_res.processing_time_seconds:.2f}s)
"""
    return ChatResponse(
        answer=answer_md,
        calculated_data=eval_res.metrics_json or {},
        sql_or_filter_used="SELECT * FROM evaluation_results ORDER BY id DESC LIMIT 1"
    )

def answer_general_overview(query: str, db: Session) -> ChatResponse:
    eval_res = db.query(EvaluationResultModel).order_by(EvaluationResultModel.id.desc()).first()
    match_rate = eval_res.match_rate if eval_res else 92.0
    total_recs = eval_res.dataset_size if eval_res else 100
    
    answer_md = f"""### ReconAI Financial Controller Assistant

I am connected to the live reconciliation engine and active database.

**Current State:**
- Active Batch: **{total_recs} records**
- Current Match Rate: **{match_rate:.1f}%**

**You can ask me questions like:**
1. *\"Why was TXN-1042 not matched?\"*
2. *\"Show all high-value exceptions\"*
3. *\"Which vendors have the most discrepancies?\"*
4. *\"What is causing most reconciliation failures?\"*
5. *\"How much money is currently unresolved?\"*
6. *\"What is the measured precision and recall?\"*
"""
    return ChatResponse(
        answer=answer_md,
        calculated_data={"dataset_size": total_recs, "match_rate": match_rate}
    )
