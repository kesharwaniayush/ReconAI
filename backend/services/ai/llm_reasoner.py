import os
import json
import re
from typing import Dict, Any, Optional, List
from backend.models.schemas import BankTransactionSchema, InvoiceSchema, LedgerEntrySchema, EvidenceBreakdown, EvidenceItem

def reason_with_llm(
    transaction: BankTransactionSchema,
    candidate_invoice: Optional[InvoiceSchema],
    candidate_ledger: Optional[LedgerEntrySchema],
    evidence: EvidenceBreakdown,
    current_confidence: float
) -> Dict[str, Any]:
    api_key = os.getenv("GEMINI_API_KEY")
    if api_key and len(api_key) > 5:
        try:
            return call_gemini_api(transaction, candidate_invoice, candidate_ledger, evidence, current_confidence, api_key)
        except Exception as e:
            # Graceful fallback to expert rule reasoning
            return expert_heuristic_reasoning(transaction, candidate_invoice, candidate_ledger, evidence, current_confidence)
    else:
        return expert_heuristic_reasoning(transaction, candidate_invoice, candidate_ledger, evidence, current_confidence)

def call_gemini_api(
    transaction: BankTransactionSchema,
    candidate_invoice: Optional[InvoiceSchema],
    candidate_ledger: Optional[LedgerEntrySchema],
    evidence: EvidenceBreakdown,
    current_confidence: float,
    api_key: str
) -> Dict[str, Any]:
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=api_key)
    
    prompt = f"""
You are an expert AI Financial Controller performing enterprise transaction reconciliation.
Evaluate whether the following Bank Transaction corresponds to the Candidate Invoice and Ledger Entry.

### Bank Transaction:
- ID: {transaction.transaction_id}
- Date: {transaction.transaction_date}
- Amount: ₹{transaction.amount:,.2f} {transaction.currency}
- Vendor: {transaction.vendor_name}
- Description: {transaction.description}
- Reference: {transaction.reference_number or 'N/A'}
- Payment Method: {transaction.payment_method}

### Candidate Invoice:
- ID: {candidate_invoice.invoice_id if candidate_invoice else 'None'}
- Date: {candidate_invoice.invoice_date if candidate_invoice else 'None'}
- Amount: ₹{candidate_invoice.amount:,.2f} if candidate_invoice else 'None'
- Vendor: {candidate_invoice.vendor_name if candidate_invoice else 'None'}
- Description: {candidate_invoice.description if candidate_invoice else 'None'}
- PO Number: {candidate_invoice.purchase_order if candidate_invoice else 'None'}

### Candidate Ledger Entry:
- ID: {candidate_ledger.ledger_id if candidate_ledger else 'None'}
- Date: {candidate_ledger.posting_date if candidate_ledger else 'None'}
- Amount: ₹{candidate_ledger.amount:,.2f} if candidate_ledger else 'None'
- Account: {candidate_ledger.account if candidate_ledger else 'None'}
- Category: {candidate_ledger.category if candidate_ledger else 'None'}

### Preliminary Computed Metrics:
- Vendor Similarity: {evidence.vendor_similarity:.1f}%
- Amount Variance: ₹{evidence.amount_difference:,.2f}
- Date Difference: {evidence.days_difference} days
- Description/Semantic Similarity: {evidence.semantic_similarity:.1f}%

Respond with ONLY valid JSON with this exact schema:
{{
  "decision": "MATCHED" | "PARTIAL_MATCH" | "EXCEPTION",
  "adjusted_confidence": <float between 0.0 and 100.0>,
  "reason": "<Concise, professional 2-3 sentence financial explanation of why this was matched or flagged>",
  "recommendation": "<Clear operational recommendation for finance operations or human reviewer>",
  "key_factors": [
    {{"factor": "<string>", "status": "SUPPORTING" | "CONTRADICTING", "impact": "<string>"}}
  ]
}}
"""
    response = client.models.generate_content(
        model="gemini-3.7-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.1
        )
    )
    
    text = response.text
    parsed = json.loads(text)
    return parsed

def expert_heuristic_reasoning(
    transaction: BankTransactionSchema,
    candidate_invoice: Optional[InvoiceSchema],
    candidate_ledger: Optional[LedgerEntrySchema],
    evidence: EvidenceBreakdown,
    current_confidence: float
) -> Dict[str, Any]:
    if not candidate_invoice:
        return {
            "decision": "EXCEPTION",
            "adjusted_confidence": 0.0,
            "reason": f"No corresponding invoice found for bank payment of ₹{transaction.amount:,.2f} to {transaction.vendor_name}. Requires vendor billing inquiry.",
            "recommendation": "Request vendor invoice or verify if payment was an advance deposit/direct debit.",
            "key_factors": [
                {"factor": "Missing Invoice", "status": "CONTRADICTING", "impact": "No matching billing record found in AP system"}
            ]
        }
        
    amt_diff = evidence.amount_difference
    days_diff = evidence.days_difference
    v_sim = evidence.vendor_similarity
    
    # 1. High confidence clean match
    if amt_diff <= 1.0 and days_diff <= 3 and v_sim >= 85.0:
        return {
            "decision": "MATCHED",
            "adjusted_confidence": max(92.0, current_confidence),
            "reason": f"Strong alignment across vendor ({candidate_invoice.vendor_name}), exact payment amount (₹{transaction.amount:,.2f}), and consistent settlement date ({days_diff}d offset).",
            "recommendation": "Auto-reconcile and close billing loop.",
            "key_factors": [
                {"factor": "Exact Amount", "status": "SUPPORTING", "impact": f"Zero variance (₹{amt_diff:,.2f})"},
                {"factor": "Vendor Match", "status": "SUPPORTING", "impact": f"{v_sim:.1f}% name consistency"},
                {"factor": "Date Proximity", "status": "SUPPORTING", "impact": f"Settled within {days_diff} days"}
            ]
        }
        
    # 2. TDS / Tax / Fee Amount Discrepancy
    if amt_diff > 1.0 and v_sim >= 80.0 and days_diff <= 5:
        pct_diff = (amt_diff / max(1, candidate_invoice.amount)) * 100
        tax_explanation = ""
        if 1.8 <= pct_diff <= 2.2:
            tax_explanation = " (Likely 2% TDS section 194C deduction)"
        elif 9.5 <= pct_diff <= 10.5:
            tax_explanation = " (Likely 10% TDS section 194J professional fees deduction)"
        elif amt_diff in [500.0, 250.0, 100.0]:
            tax_explanation = " (Likely standard bank wire/processing fee deduction)"
            
        return {
            "decision": "PARTIAL_MATCH",
            "adjusted_confidence": min(88.0, max(75.0, current_confidence)),
            "reason": f"Vendor name and transaction dates strongly align with {candidate_invoice.invoice_id}, but amount differs by ₹{amt_diff:,.2f} ({pct_diff:.1f}%){tax_explanation}.",
            "recommendation": "Review tax deduction certificates / fee ledger before approving.",
            "key_factors": [
                {"factor": "Vendor Alignment", "status": "SUPPORTING", "impact": f"{v_sim:.1f}% match on {candidate_invoice.vendor_name}"},
                {"factor": "Amount Variance", "status": "CONTRADICTING", "impact": f"₹{amt_diff:,.2f} difference{tax_explanation}"},
                {"factor": "Date Alignment", "status": "SUPPORTING", "impact": f"{days_diff} days offset"}
            ]
        }
        
    # 3. Date Transit Discrepancy
    if days_diff > 5 and amt_diff <= 1.0 and v_sim >= 80.0:
        return {
            "decision": "PARTIAL_MATCH",
            "adjusted_confidence": min(85.0, max(75.0, current_confidence)),
            "reason": f"Exact amount match for {candidate_invoice.vendor_name}, but payment occurred {days_diff} days after invoice date, exceeding standard 5-day settlement window.",
            "recommendation": "Verify payment terms and transit schedule with accounts payable.",
            "key_factors": [
                {"factor": "Amount Consistency", "status": "SUPPORTING", "impact": f"Exact match ₹{transaction.amount:,.2f}"},
                {"factor": "Date Lag", "status": "CONTRADICTING", "impact": f"{days_diff} days delay in posting"}
            ]
        }
        
    # 4. Low confidence / ambiguous exception
    return {
        "decision": "EXCEPTION",
        "adjusted_confidence": min(70.0, current_confidence),
        "reason": f"Multiple discrepancies detected: Vendor similarity {v_sim:.1f}%, amount variance ₹{amt_diff:,.2f}, date offset {days_diff} days.",
        "recommendation": "Human financial controller investigation required.",
        "key_factors": [
            {"factor": "Vendor Variance", "status": "CONTRADICTING", "impact": f"Low similarity {v_sim:.1f}%"},
            {"factor": "Amount Variance", "status": "CONTRADICTING", "impact": f"₹{amt_diff:,.2f} difference"},
            {"factor": "Date Lag", "status": "CONTRADICTING", "impact": f"{days_diff} days offset"}
        ]
    }
