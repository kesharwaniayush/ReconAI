import random
from datetime import datetime, timedelta, date
from typing import List, Dict, Tuple, Any
from backend.models.schemas import BankTransactionSchema, InvoiceSchema, LedgerEntrySchema

VENDORS = [
    {
        "canonical": "AWS",
        "raw_names": ["AMAZON WEB SERVICES", "AWS CLOUD SERVICES", "AMAZON WS INDIA", "AWS*EC2 COMPUTE"],
        "category": "Cloud & Infrastructure",
        "account": "6010 - IT Hosting & Cloud Infrastructure",
        "typical_amounts": [18500.0, 45200.0, 128000.0, 320000.0, 94500.0],
        "desc_patterns": ["Monthly Cloud Hosting EC2/S3", "AWS Compute & Database Cluster", "Cloud Infrastructure Usage"]
    },
    {
        "canonical": "MICROSOFT",
        "raw_names": ["MICROSOFT CORP", "MICROSOFT AZURE IN", "MSFT*ONLINE SERVICES", "MICROSOFT INDIA PVT LTD"],
        "category": "Software Subscriptions",
        "account": "6020 - Software Licenses & SaaS",
        "typical_amounts": [24000.0, 56000.0, 185000.0, 210000.0],
        "desc_patterns": ["Microsoft 365 Enterprise Seats", "Azure DevOps & Cloud Compute", "MSFT Enterprise Agreement"]
    },
    {
        "canonical": "GOOGLE",
        "raw_names": ["GOOGLE CLOUD INDIA", "GOOGLE WORKSPACE", "GOOG*SVCS", "GOOGLE IRELAND LTD"],
        "category": "Cloud & Infrastructure",
        "account": "6010 - IT Hosting & Cloud Infrastructure",
        "typical_amounts": [32000.0, 78000.0, 145000.0, 290000.0],
        "desc_patterns": ["Google Workspace Business Plus", "GCP BigQuery & Cloud Storage", "Google Enterprise Cloud"]
    },
    {
        "canonical": "TATA CONSULTANCY SERVICES",
        "raw_names": ["TCS LIMITED", "TATA CONSULTANCY", "TCS CONSULTING SVCS", "TATA CONS SERVICES LTD"],
        "category": "Professional Services",
        "account": "6030 - Consulting & Legal Fees",
        "typical_amounts": [150000.0, 350000.0, 500000.0, 850000.0],
        "desc_patterns": ["ERP System Implementation Consulting", "IT Architecture Advisory Retainer", "Quarterly Technology Audit"]
    },
    {
        "canonical": "INFOSYS",
        "raw_names": ["INFOSYS LIMITED", "INFY TECH SERVICES", "INFOSYS LTD BANGALORE", "INFOSYS SOLUTIONS"],
        "category": "Professional Services",
        "account": "6030 - Consulting & Legal Fees",
        "typical_amounts": [120000.0, 280000.0, 420000.0, 750000.0],
        "desc_patterns": ["Software Engineering Staff Augmentation", "Core Banking Integration Advisory", "DevOps Consulting Support"]
    },
    {
        "canonical": "SWIGGY",
        "raw_names": ["SWIGGY CORPORATE", "BUNDL TECHNOLOGIES PVT LTD", "SWIGGY MEALS IN", "SWIGGY*CAFE"],
        "category": "Employee Welfare & Catering",
        "account": "6040 - Employee Welfare & Meals",
        "typical_amounts": [4500.0, 12800.0, 28500.0, 48000.0],
        "desc_patterns": ["Late Night Team Meals & Pantry Refreshments", "Quarterly All-Hands Catering", "Executive Board Meeting Catering"]
    },
    {
        "canonical": "ZOMATO",
        "raw_names": ["ZOMATO LIMITED", "ZOMATO DINING IN", "ZOMATO*CORPORATE MEALS"],
        "category": "Employee Welfare & Catering",
        "account": "6040 - Employee Welfare & Meals",
        "typical_amounts": [3800.0, 9500.0, 19200.0, 34000.0],
        "desc_patterns": ["Office Lunch & Team Celebration Order", "Client Lunch Catering", "Pantry Beverage Supplies"]
    },
    {
        "canonical": "UBER",
        "raw_names": ["UBER INDIA SYSTEMS", "UBER B.V. AMSTERDAM", "UBER*TRIP CORPORATE", "UBER RIDES IN"],
        "category": "Travel & Transportation",
        "account": "6050 - Travel & Lodging",
        "typical_amounts": [2400.0, 7800.0, 18500.0, 42000.0],
        "desc_patterns": ["Employee Airport Rides & Local Conveyance", "Client On-Site Visit Travel", "Executive Transportation"]
    },
    {
        "canonical": "MAKEMYTRIP",
        "raw_names": ["MAKEMYTRIP INDIA PVT LTD", "MMT CORPORATE TRAVEL", "MAKEMYTRIP*FLIGHTS"],
        "category": "Travel & Transportation",
        "account": "6050 - Travel & Lodging",
        "typical_amounts": [35000.0, 89000.0, 165000.0, 240000.0],
        "desc_patterns": ["Annual Leadership Summit Flight Bookings", "Client On-Site Visit Hotel Stays", "Corporate Flight Tickets DEL-BLR"]
    },
    {
        "canonical": "DELL TECHNOLOGIES",
        "raw_names": ["DELL INDIA PVT LTD", "DELL COMPUTERS IN", "DELL TECHNOLOGIES GLOBAL"],
        "category": "Office Equipment & Hardware",
        "account": "6060 - Hardware & Equipment",
        "typical_amounts": [95000.0, 240000.0, 480000.0, 920000.0],
        "desc_patterns": ["Dell Latitude 7440 Developer Laptops", "Dell 27-inch 4K Monitors Batch", "Server Rack Upgrades"]
    },
    {
        "canonical": "BHARTI AIRTEL",
        "raw_names": ["BHARTI AIRTEL LTD", "AIRTEL BROADBAND CORP", "AIRTEL LEASED LINE IN"],
        "category": "Utilities & Internet",
        "account": "6070 - Utilities & Telecom",
        "typical_amounts": [15000.0, 38000.0, 75000.0, 110000.0],
        "desc_patterns": ["Primary 1Gbps Dedicated Leased Line Internet", "Corporate Mobile Postpaid Pool", "Data Center Dark Fiber Link"]
    },
    {
        "canonical": "RAZORPAY",
        "raw_names": ["RAZORPAY SOFTWARE PVT LTD", "RAZORPAY GATEWAY IN", "RAZORPAY*FEES"],
        "category": "Bank & Gateway Charges",
        "account": "6080 - Payment Gateway & Processing Fees",
        "typical_amounts": [12400.0, 34500.0, 89000.0, 175000.0],
        "desc_patterns": ["Monthly PG Merchant Processing Fees", "Subscription Billing Settlement Fees", "Card Transaction Interchange Fees"]
    },
    {
        "canonical": "SLACK",
        "raw_names": ["SLACK TECHNOLOGIES LLC", "SLACK*SUBSCRIPTION", "SLACK ENTERPRISE GRID"],
        "category": "Software Subscriptions",
        "account": "6020 - Software Licenses & SaaS",
        "typical_amounts": [28000.0, 65000.0, 130000.0],
        "desc_patterns": ["Slack Enterprise Grid 150 User Seats", "Annual Slack Pro Plan Renewal", "Slack Collaboration Suite"]
    },
    {
        "canonical": "GITHUB",
        "raw_names": ["GITHUB INC", "GITHUB*ENTERPRISE", "GITHUB SVCS SAN FRANCISCO"],
        "category": "Software Subscriptions",
        "account": "6020 - Software Licenses & SaaS",
        "typical_amounts": [18000.0, 42000.0, 95000.0],
        "desc_patterns": ["GitHub Enterprise Server & Copilot Seats", "GitHub Actions CI/CD Compute", "GitHub Organization Subscription"]
    },
    {
        "canonical": "OFFICE DEPOT",
        "raw_names": ["OFFICE SUPPLIES DEPOT", "OFFICE DEPOT INDIA", "OFFICE DEPOT CORP"],
        "category": "Office Supplies",
        "account": "6090 - Office Supplies & Stationery",
        "typical_amounts": [8500.0, 19500.0, 38000.0],
        "desc_patterns": ["Office Stationery & Ergonomic Accessories", "Pantry Paper Products & Supplies", "Conference Room Whiteboards & Cables"]
    }
]

PAYMENT_METHODS = ["NEFT", "RTGS", "UPI", "CORPORATE_CARD", "WIRE"]
PAYMENT_PREFIXES = ["NEFT/", "UPI/", "IMPS/", "RTGS/", "POS/", "ACH/", "IN*"]

def generate_synthetic_financial_dataset(
    record_count: int = 100,
    seed: int = 42
) -> Tuple[List[BankTransactionSchema], List[InvoiceSchema], List[LedgerEntrySchema]]:
    random.seed(seed)
    base_date = date(2026, 7, 1)
    
    bank_transactions = []
    invoices = []
    ledger_entries = []
    
    # Exact distribution counts targeting exactly record_count
    exact_count = int(record_count * 0.65)
    fuzzy_count = int(record_count * 0.12)
    amount_mismatch_count = int(record_count * 0.08)
    date_mismatch_count = int(record_count * 0.05)
    duplicate_pairs = max(1, int(record_count * 0.02)) # 2 records per pair
    duplicate_records_total = duplicate_pairs * 2
    
    unmatched_count = record_count - (exact_count + fuzzy_count + amount_mismatch_count + date_mismatch_count + duplicate_records_total)
    if unmatched_count < 1:
        unmatched_count = 1
        exact_count = record_count - (fuzzy_count + amount_mismatch_count + date_mismatch_count + duplicate_records_total + unmatched_count)
        
    idx = 1
    
    # 1. Exact Matches (65%)
    for _ in range(exact_count):
        vendor_info = random.choice(VENDORS)
        txn_id = f"TXN-{1000 + idx}"
        inv_id = f"INV-2026-{2000 + idx}"
        led_id = f"LED-{3000 + idx}"
        po_num = f"PO-900{idx}"
        ref_num = f"REF{random.randint(100000, 999999)}"
        
        amt = random.choice(vendor_info["typical_amounts"]) + round(random.uniform(0, 999), 2)
        days_offset = random.randint(1, 45)
        inv_date = base_date + timedelta(days=days_offset)
        txn_date = inv_date + timedelta(days=random.choice([0, 1]))
        led_date = txn_date
        
        desc = random.choice(vendor_info["desc_patterns"])
        prefix = random.choice(PAYMENT_PREFIXES)
        bank_desc = f"{prefix}{vendor_info['canonical']} - {desc} {inv_id}"
        
        bank_transactions.append(BankTransactionSchema(
            transaction_id=txn_id,
            transaction_date=txn_date.isoformat(),
            amount=amt,
            currency="INR",
            description=bank_desc,
            vendor_name=vendor_info["canonical"],
            reference_number=ref_num,
            payment_method=random.choice(PAYMENT_METHODS),
            account_id="ACC-001-HDFC",
            raw_data={
                "ground_truth_invoice_id": inv_id,
                "ground_truth_ledger_id": led_id,
                "ground_truth_status": "MATCHED",
                "scenario": "EXACT_MATCH"
            }
        ))
        
        invoices.append(InvoiceSchema(
            invoice_id=inv_id,
            invoice_date=inv_date.isoformat(),
            due_date=(inv_date + timedelta(days=30)).isoformat(),
            vendor_name=vendor_info["canonical"],
            amount=amt,
            currency="INR",
            purchase_order=po_num,
            description=desc,
            tax_amount=round(amt * 0.18, 2),
            status="PAID"
        ))
        
        ledger_entries.append(LedgerEntrySchema(
            ledger_id=led_id,
            posting_date=led_date.isoformat(),
            account=vendor_info["account"],
            vendor_name=vendor_info["canonical"],
            amount=amt,
            reference=ref_num,
            description=f"Payment for {inv_id} - {desc}",
            debit_credit="DEBIT",
            category=vendor_info["category"]
        ))
        idx += 1
        
    # 2. Fuzzy Matches (12%)
    for _ in range(fuzzy_count):
        vendor_info = random.choice(VENDORS)
        txn_id = f"TXN-{1000 + idx}"
        inv_id = f"INV-2026-{2000 + idx}"
        led_id = f"LED-{3000 + idx}"
        po_num = f"PO-900{idx}"
        ref_num = f"REF{random.randint(100000, 999999)}"
        
        amt = random.choice(vendor_info["typical_amounts"]) + round(random.uniform(0, 999), 2)
        days_offset = random.randint(1, 45)
        inv_date = base_date + timedelta(days=days_offset)
        txn_date = inv_date + timedelta(days=random.choice([1, 2, 3]))
        led_date = txn_date
        
        raw_vendor = random.choice(vendor_info["raw_names"])
        desc = random.choice(vendor_info["desc_patterns"])
        prefix = random.choice(PAYMENT_PREFIXES)
        bank_desc = f"{prefix}{raw_vendor}*SERVICES {desc}"
        
        bank_transactions.append(BankTransactionSchema(
            transaction_id=txn_id,
            transaction_date=txn_date.isoformat(),
            amount=amt,
            currency="INR",
            description=bank_desc,
            vendor_name=raw_vendor,
            reference_number=ref_num,
            payment_method=random.choice(PAYMENT_METHODS),
            account_id="ACC-001-HDFC",
            raw_data={
                "ground_truth_invoice_id": inv_id,
                "ground_truth_ledger_id": led_id,
                "ground_truth_status": "MATCHED",
                "scenario": "FUZZY_VENDOR_MATCH"
            }
        ))
        
        invoices.append(InvoiceSchema(
            invoice_id=inv_id,
            invoice_date=inv_date.isoformat(),
            due_date=(inv_date + timedelta(days=30)).isoformat(),
            vendor_name=vendor_info["canonical"],
            amount=amt,
            currency="INR",
            purchase_order=po_num,
            description=desc,
            tax_amount=round(amt * 0.18, 2),
            status="PAID"
        ))
        
        ledger_entries.append(LedgerEntrySchema(
            ledger_id=led_id,
            posting_date=led_date.isoformat(),
            account=vendor_info["account"],
            vendor_name=vendor_info["canonical"],
            amount=amt,
            reference=ref_num,
            description=f"Settlement for {desc} ({raw_vendor})",
            debit_credit="DEBIT",
            category=vendor_info["category"]
        ))
        idx += 1

    # 3. Amount Mismatches (8%)
    for _ in range(amount_mismatch_count):
        vendor_info = random.choice(VENDORS)
        txn_id = f"TXN-{1000 + idx}"
        inv_id = f"INV-2026-{2000 + idx}"
        led_id = f"LED-{3000 + idx}"
        po_num = f"PO-900{idx}"
        ref_num = f"REF{random.randint(100000, 999999)}"
        
        invoice_amt = random.choice(vendor_info["typical_amounts"])
        discrepancy_type = random.choice(["TDS_2", "TDS_10", "BANK_FEE_500", "ROUNDING_DIFF"])
        if discrepancy_type == "TDS_2":
            bank_amt = round(invoice_amt * 0.98, 2)
            notes = "2% TDS Deduction"
        elif discrepancy_type == "TDS_10":
            bank_amt = round(invoice_amt * 0.90, 2)
            notes = "10% TDS Section 194J Deduction"
        elif discrepancy_type == "BANK_FEE_500":
            bank_amt = round(invoice_amt - 500.0, 2)
            notes = "₹500 Bank Processing Charge Deduction"
        else:
            bank_amt = round(invoice_amt - 250.0, 2)
            notes = "₹250 Variance"
            
        days_offset = random.randint(1, 45)
        inv_date = base_date + timedelta(days=days_offset)
        txn_date = inv_date + timedelta(days=2)
        led_date = txn_date
        
        desc = random.choice(vendor_info["desc_patterns"])
        prefix = random.choice(PAYMENT_PREFIXES)
        
        bank_transactions.append(BankTransactionSchema(
            transaction_id=txn_id,
            transaction_date=txn_date.isoformat(),
            amount=bank_amt,
            currency="INR",
            description=f"{prefix}{vendor_info['canonical']} - {desc} {inv_id}",
            vendor_name=vendor_info["canonical"],
            reference_number=ref_num,
            payment_method="NEFT",
            account_id="ACC-001-HDFC",
            raw_data={
                "ground_truth_invoice_id": inv_id,
                "ground_truth_ledger_id": led_id,
                "ground_truth_status": "PARTIAL_MATCH",
                "discrepancy_notes": notes,
                "scenario": "AMOUNT_MISMATCH"
            }
        ))
        
        invoices.append(InvoiceSchema(
            invoice_id=inv_id,
            invoice_date=inv_date.isoformat(),
            due_date=(inv_date + timedelta(days=30)).isoformat(),
            vendor_name=vendor_info["canonical"],
            amount=invoice_amt,
            currency="INR",
            purchase_order=po_num,
            description=desc,
            tax_amount=round(invoice_amt * 0.18, 2),
            status="ISSUED"
        ))
        
        ledger_entries.append(LedgerEntrySchema(
            ledger_id=led_id,
            posting_date=led_date.isoformat(),
            account=vendor_info["account"],
            vendor_name=vendor_info["canonical"],
            amount=invoice_amt,
            reference=ref_num,
            description=f"Accrual for {inv_id} - {desc}",
            debit_credit="DEBIT",
            category=vendor_info["category"]
        ))
        idx += 1

    # 4. Date Mismatches (5%)
    for _ in range(date_mismatch_count):
        vendor_info = random.choice(VENDORS)
        txn_id = f"TXN-{1000 + idx}"
        inv_id = f"INV-2026-{2000 + idx}"
        led_id = f"LED-{3000 + idx}"
        po_num = f"PO-900{idx}"
        ref_num = f"REF{random.randint(100000, 999999)}"
        
        amt = random.choice(vendor_info["typical_amounts"])
        days_offset = random.randint(1, 30)
        inv_date = base_date + timedelta(days=days_offset)
        txn_date = inv_date + timedelta(days=random.randint(8, 15))
        led_date = txn_date
        
        desc = random.choice(vendor_info["desc_patterns"])
        prefix = random.choice(PAYMENT_PREFIXES)
        
        bank_transactions.append(BankTransactionSchema(
            transaction_id=txn_id,
            transaction_date=txn_date.isoformat(),
            amount=amt,
            currency="INR",
            description=f"{prefix}{vendor_info['canonical']} - {desc} {inv_id}",
            vendor_name=vendor_info["canonical"],
            reference_number=ref_num,
            payment_method="NEFT",
            account_id="ACC-001-HDFC",
            raw_data={
                "ground_truth_invoice_id": inv_id,
                "ground_truth_ledger_id": led_id,
                "ground_truth_status": "PARTIAL_MATCH",
                "scenario": "DATE_MISMATCH"
            }
        ))
        
        invoices.append(InvoiceSchema(
            invoice_id=inv_id,
            invoice_date=inv_date.isoformat(),
            due_date=(inv_date + timedelta(days=30)).isoformat(),
            vendor_name=vendor_info["canonical"],
            amount=amt,
            currency="INR",
            purchase_order=po_num,
            description=desc,
            tax_amount=round(amt * 0.18, 2),
            status="ISSUED"
        ))
        
        ledger_entries.append(LedgerEntrySchema(
            ledger_id=led_id,
            posting_date=led_date.isoformat(),
            account=vendor_info["account"],
            vendor_name=vendor_info["canonical"],
            amount=amt,
            reference=ref_num,
            description=f"Payment for {inv_id} - {desc}",
            debit_credit="DEBIT",
            category=vendor_info["category"]
        ))
        idx += 1

    # 5. Duplicate Transactions (pairs)
    for _ in range(duplicate_pairs):
        vendor_info = random.choice(VENDORS)
        orig_txn_id = f"TXN-{1000 + idx}"
        dup_txn_id = f"TXN-{1000 + idx}-DUP"
        inv_id = f"INV-2026-{2000 + idx}"
        led_id = f"LED-{3000 + idx}"
        po_num = f"PO-900{idx}"
        ref_num = f"REF{random.randint(100000, 999999)}"
        
        amt = random.choice(vendor_info["typical_amounts"])
        days_offset = random.randint(1, 45)
        inv_date = base_date + timedelta(days=days_offset)
        txn_date = inv_date + timedelta(days=1)
        
        desc = random.choice(vendor_info["desc_patterns"])
        prefix = random.choice(PAYMENT_PREFIXES)
        bank_desc = f"{prefix}{vendor_info['canonical']} - {desc} {inv_id}"
        
        # Primary Txn
        bank_transactions.append(BankTransactionSchema(
            transaction_id=orig_txn_id,
            transaction_date=txn_date.isoformat(),
            amount=amt,
            currency="INR",
            description=bank_desc,
            vendor_name=vendor_info["canonical"],
            reference_number=ref_num,
            payment_method="NEFT",
            account_id="ACC-001-HDFC",
            raw_data={
                "ground_truth_invoice_id": inv_id,
                "ground_truth_ledger_id": led_id,
                "ground_truth_status": "MATCHED",
                "scenario": "ORIGINAL_OF_DUPLICATE"
            }
        ))
        
        # Duplicate Txn
        bank_transactions.append(BankTransactionSchema(
            transaction_id=dup_txn_id,
            transaction_date=txn_date.isoformat(),
            amount=amt,
            currency="INR",
            description=f"{bank_desc} (DUPLICATE DEBIT)",
            vendor_name=vendor_info["canonical"],
            reference_number=ref_num,
            payment_method="NEFT",
            account_id="ACC-001-HDFC",
            raw_data={
                "ground_truth_invoice_id": None,
                "ground_truth_ledger_id": None,
                "ground_truth_status": "DUPLICATE",
                "scenario": "DUPLICATE_TRANSACTION"
            }
        ))
        
        invoices.append(InvoiceSchema(
            invoice_id=inv_id,
            invoice_date=inv_date.isoformat(),
            due_date=(inv_date + timedelta(days=30)).isoformat(),
            vendor_name=vendor_info["canonical"],
            amount=amt,
            currency="INR",
            purchase_order=po_num,
            description=desc,
            tax_amount=round(amt * 0.18, 2),
            status="PAID"
        ))
        
        ledger_entries.append(LedgerEntrySchema(
            ledger_id=led_id,
            posting_date=txn_date.isoformat(),
            account=vendor_info["account"],
            vendor_name=vendor_info["canonical"],
            amount=amt,
            reference=ref_num,
            description=f"Payment for {inv_id} - {desc}",
            debit_credit="DEBIT",
            category=vendor_info["category"]
        ))
        idx += 1

    # 6. Completely Unmatched Records
    for _ in range(unmatched_count):
        vendor_info = random.choice(VENDORS)
        txn_id = f"TXN-{1000 + idx}"
        ref_num = f"REF{random.randint(100000, 999999)}"
        amt = random.choice([250000.0, 185000.0, 75000.0, 48000.0])
        days_offset = random.randint(1, 45)
        txn_date = base_date + timedelta(days=days_offset)
        
        bank_desc = f"DIRECT DEBIT/{vendor_info['canonical']} UNKNOWN CHARGE {ref_num}"
        
        bank_transactions.append(BankTransactionSchema(
            transaction_id=txn_id,
            transaction_date=txn_date.isoformat(),
            amount=amt,
            currency="INR",
            description=bank_desc,
            vendor_name=f"UNKNOWN {vendor_info['canonical']} ENTITY",
            reference_number=ref_num,
            payment_method="WIRE",
            account_id="ACC-001-HDFC",
            raw_data={
                "ground_truth_invoice_id": None,
                "ground_truth_ledger_id": None,
                "ground_truth_status": "EXCEPTION",
                "scenario": "MISSING_INVOICE_UNMATCHED"
            }
        ))
        idx += 1
        
    return (bank_transactions, invoices, ledger_entries)
