import pytest
from datetime import date
from backend.services.reconciliation.normalizer import (
    normalize_vendor_name, normalize_description,
    normalize_amount, normalize_date, normalize_reference
)

def test_vendor_normalization_canonical():
    assert normalize_vendor_name("AMZN Mktp IN*123") == "AMAZON"
    assert normalize_vendor_name("Amazon Marketplace India") == "AMAZON"
    assert normalize_vendor_name("AMAZON WEB SERVICES") == "AWS"
    assert normalize_vendor_name("AWS CLOUD SERVICES") == "AWS"
    assert normalize_vendor_name("MICROSOFT CORP") == "MICROSOFT"
    assert normalize_vendor_name("MICROSOFT AZURE IN") == "MICROSOFT"
    assert normalize_vendor_name("GOOGLE CLOUD INDIA") == "GOOGLE"
    assert normalize_vendor_name("TCS LIMITED") == "TATA CONSULTANCY SERVICES"
    assert normalize_vendor_name("INFOSYS LIMITED") == "INFOSYS"
    assert normalize_vendor_name("SWIGGY CORPORATE") == "SWIGGY"

def test_vendor_normalization_legal_suffixes():
    assert normalize_vendor_name("ACME CONSULTING PVT LTD") == "ACME CONSULTING"
    assert normalize_vendor_name("GLOBAL LOGISTICS LLC") == "GLOBAL LOGISTICS"
    assert normalize_vendor_name("APEX SYSTEMS INC") == "APEX SYSTEMS"

def test_description_normalization():
    assert "AMAZON" in normalize_description("NEFT/AMAZON - Cloud Hosting")
    assert "SWIGGY" in normalize_description("UPI/SWIGGY*MEALS Bangalore")
    assert "DELL" in normalize_description("IMPS/DELL INDIA Hardware")

def test_amount_normalization():
    assert normalize_amount(50000) == 50000.0
    assert normalize_amount("50,000.50") == 50000.50
    assert normalize_amount("₹ 49,500.00") == 49500.00
    assert normalize_amount("-1250.75") == 1250.75

def test_date_normalization():
    assert normalize_date("2026-08-15") == date(2026, 8, 15)
    assert normalize_date("15-08-2026") == date(2026, 8, 15)
    assert normalize_date("15/08/2026") == date(2026, 8, 15)
    assert normalize_date("15 Aug 2026") == date(2026, 8, 15)

def test_reference_normalization():
    assert normalize_reference("REF-908234") == "REF908234"
    assert normalize_reference("po # 1234/abc") == "PO1234ABC"
