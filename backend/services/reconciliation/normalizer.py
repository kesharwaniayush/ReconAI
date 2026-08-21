import re
from datetime import datetime, date
from typing import Optional, Union

# Vendor canonical dictionary for normalization (ordered / checked from longest to shortest key)
VENDOR_CANONICAL_MAP = {
    "AMAZON WEB SERVICES": "AWS",
    "AWS CLOUD SERVICES": "AWS",
    "AWS EC2 COMPUTE": "AWS",
    "AMAZON MARKETPLACE": "AMAZON",
    "AMZN MKTPLACE": "AMAZON",
    "AMAZON WS INDIA": "AWS",
    "AMAZON": "AMAZON",
    "AMZN": "AMAZON",
    "AWS": "AWS",
    "MICROSOFT AZURE IN": "MICROSOFT",
    "MICROSOFT AZURE": "MICROSOFT",
    "MICROSOFT INDIA PVT LTD": "MICROSOFT",
    "MICROSOFT CORP": "MICROSOFT",
    "MICROSOFT": "MICROSOFT",
    "MSFT": "MICROSOFT",
    "GOOGLE WORKSPACE": "GOOGLE",
    "GOOGLE CLOUD INDIA": "GOOGLE",
    "GOOGLE CLOUD": "GOOGLE",
    "GOOGLE IRELAND LTD": "GOOGLE",
    "GOOGLE": "GOOGLE",
    "GOOG": "GOOGLE",
    "TATA CONSULTANCY SERVICES": "TATA CONSULTANCY SERVICES",
    "TATA CONSULTANCY": "TATA CONSULTANCY SERVICES",
    "TATA CONS SERVICES LTD": "TATA CONSULTANCY SERVICES",
    "TCS LIMITED": "TATA CONSULTANCY SERVICES",
    "TCS": "TATA CONSULTANCY SERVICES",
    "INFOSYS LIMITED": "INFOSYS",
    "INFOSYS LTD BANGALORE": "INFOSYS",
    "INFY TECH SERVICES": "INFOSYS",
    "INFOSYS": "INFOSYS",
    "INFY": "INFOSYS",
    "WIPRO LIMITED": "WIPRO",
    "WIPRO": "WIPRO",
    "BUNDL TECHNOLOGIES PVT LTD": "SWIGGY",
    "BUNDL TECHNOLOGIES": "SWIGGY",
    "SWIGGY CORPORATE": "SWIGGY",
    "SWIGGY MEALS IN": "SWIGGY",
    "SWIGGY": "SWIGGY",
    "ZOMATO LIMITED": "ZOMATO",
    "ZOMATO DINING IN": "ZOMATO",
    "ZOMATO": "ZOMATO",
    "UBER INDIA SYSTEMS": "UBER",
    "UBER B.V. AMSTERDAM": "UBER",
    "UBER B.V.": "UBER",
    "UBER INDIA": "UBER",
    "UBER": "UBER",
    "MAKEMYTRIP INDIA PVT LTD": "MAKEMYTRIP",
    "MMT CORPORATE TRAVEL": "MAKEMYTRIP",
    "MAKEMYTRIP": "MAKEMYTRIP",
    "DELL INDIA PVT LTD": "DELL TECHNOLOGIES",
    "DELL COMPUTERS IN": "DELL TECHNOLOGIES",
    "DELL TECHNOLOGIES": "DELL TECHNOLOGIES",
    "DELL": "DELL TECHNOLOGIES",
    "BHARTI AIRTEL LTD": "BHARTI AIRTEL",
    "BHARTI AIRTEL": "BHARTI AIRTEL",
    "AIRTEL": "BHARTI AIRTEL",
    "RELIANCE JIO": "RELIANCE JIO",
    "JIO": "RELIANCE JIO",
    "RAZORPAY SOFTWARE PVT LTD": "RAZORPAY",
    "RAZORPAY SOFTWARE": "RAZORPAY",
    "RAZORPAY": "RAZORPAY",
    "STRIPE PAYMENTS": "STRIPE",
    "STRIPE": "STRIPE",
    "SLACK TECHNOLOGIES LLC": "SLACK",
    "SLACK TECHNOLOGIES": "SLACK",
    "SLACK": "SLACK",
    "GITHUB INC": "GITHUB",
    "GITHUB": "GITHUB",
    "OFFICE SUPPLIES DEPOT": "OFFICE DEPOT",
    "OFFICE DEPOT INDIA": "OFFICE DEPOT",
    "OFFICE DEPOT": "OFFICE DEPOT"
}

LEGAL_SUFFIX_REGEX = re.compile(
    r"\b(PVT\s*LTD|PRIVATE\s*LIMITED|LIMITED|LTD|LLC|INC|INCORPORATED|CORP|CORPORATION|TECHNOLOGIES|SERVICES|SOLUTIONS|CO|INDIA|B\.V\.|GMBH|ENTERPRISES|HOLDINGS)\b",
    re.IGNORECASE
)

PAYMENT_PREFIX_REGEX = re.compile(
    r"^(NEFT/|UPI/|IMPS/|RTGS/|POS/|ATM/|ACH/|WIRE/|IN\*|TXN\*|BILL\*|PYMT\*|DR/|CR/|FT/)+",
    re.IGNORECASE
)

# Sorted list of canonical keys by descending length
SORTED_CANONICAL_KEYS = sorted(VENDOR_CANONICAL_MAP.keys(), key=len, reverse=True)

def normalize_text(text: Optional[str]) -> str:
    if not text:
        return ""
    text = text.strip().upper()
    text = re.sub(r"[\r\n\t]+", " ", text)
    text = re.sub(r"[^A-Z0-9\s\-_/]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

def normalize_vendor_name(vendor_name: Optional[str]) -> str:
    if not vendor_name:
        return ""
    
    clean = vendor_name.strip().upper()
    clean = re.sub(r"[\*\#\_]", " ", clean)
    clean = re.sub(r"\s+", " ", clean).strip()
    
    # Check longest match first
    for key in SORTED_CANONICAL_KEYS:
        if clean == key or clean.startswith(key + " ") or (" " + key + " ") in (" " + clean + " ") or clean.endswith(" " + key):
            return VENDOR_CANONICAL_MAP[key]
            
    # Remove legal suffixes
    clean_stripped = LEGAL_SUFFIX_REGEX.sub("", clean)
    clean_stripped = re.sub(r"[^A-Z0-9\s]", " ", clean_stripped)
    clean_stripped = re.sub(r"\s+", " ", clean_stripped).strip()
    
    return clean_stripped if clean_stripped else clean

def normalize_description(desc: Optional[str]) -> str:
    if not desc:
        return ""
    clean = desc.strip()
    clean = PAYMENT_PREFIX_REGEX.sub("", clean).strip()
    clean = re.sub(r"[\*\#\_]", " ", clean)
    clean = re.sub(r"\s+", " ", clean).strip().upper()
    return clean

def normalize_amount(amount: Union[float, int, str]) -> float:
    if isinstance(amount, (int, float)):
        return round(abs(float(amount)), 2)
    if not amount:
        return 0.0
    cleaned = re.sub(r"[^\d.-]", "", str(amount))
    try:
        return round(abs(float(cleaned)), 2)
    except ValueError:
        return 0.0

def normalize_date(date_val: Union[str, date, datetime]) -> Optional[date]:
    if isinstance(date_val, datetime):
        return date_val.date()
    if isinstance(date_val, date):
        return date_val
    if not date_val:
        return None
    
    s = str(date_val).strip()
    formats = [
        "%Y-%m-%d",
        "%d-%m-%Y",
        "%d/%m/%Y",
        "%Y/%m/%d",
        "%d %b %Y",
        "%d-%b-%Y",
        "%d %B %Y",
        "%B %d, %Y",
        "%b %d, %Y"
    ]
    for fmt in formats:
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    return None

def normalize_reference(ref: Optional[str]) -> str:
    if not ref:
        return ""
    clean = re.sub(r"[^A-Z0-9]", "", str(ref).upper())
    return clean
