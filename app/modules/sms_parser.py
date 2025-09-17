import re
from datetime import datetime
from typing import Optional, Dict

CURRENCY_REGEX = r"(?P<currency>INR|USD|EUR|GBP|Rs\.?|₹)"
AMOUNT_REGEX = r"(?P<amount>[0-9]+(?:[,][0-9]{3})*(?:\.[0-9]{1,2})?)"
DATE_REGEX = r"(?P<date>\d{1,2}[-/ ](?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec|\d{1,2})[-/ ]\d{2,4}|\d{4}-\d{2}-\d{2})"
REF_REGEX = r"(?:(?:Ref(?:erence)?|Txn|Trans(?:action)?)\s*[:#-]?\s*(?P<txn_ref>[A-Za-z0-9-]+))"
MERCHANT_REGEX = r"(?:at|to|from)\s+(?P<merchant>[A-Za-z0-9 &._-]{2,})"

OTP_PATTERNS = [
    r"\bOTP\b",
    r"one[- ]time password",
]


def _is_otp(text: str) -> bool:
    lower = text.lower()
    for pat in OTP_PATTERNS:
        if re.search(pat, lower, flags=re.IGNORECASE):
            return True
    return False


def _normalize_currency(symbol: str) -> str:
    symbol = symbol.strip().replace(".", "")
    if symbol in {"Rs", "Rs", "₹"}:
        return "INR"
    return symbol.upper()


def parse_sms(raw_text: str) -> Optional[Dict]:
    if not raw_text or _is_otp(raw_text):
        return None

    text = " ".join(raw_text.split())

    amount_match = re.search(CURRENCY_REGEX + r"\s*" + AMOUNT_REGEX, text, flags=re.IGNORECASE)
    if not amount_match:
        amount_match = re.search(AMOUNT_REGEX + r"\s*" + CURRENCY_REGEX, text, flags=re.IGNORECASE)

    currency = None
    amount = None
    if amount_match:
        if "currency" in amount_match.groupdict() and amount_match.group("currency"):
            currency = _normalize_currency(amount_match.group("currency"))
        if "amount" in amount_match.groupdict() and amount_match.group("amount"):
            amount = float(amount_match.group("amount").replace(",", ""))

    date = None
    date_match = re.search(DATE_REGEX, text, flags=re.IGNORECASE)
    if date_match:
        raw_date = date_match.group("date")
        for fmt in ["%Y-%m-%d", "%d-%b-%Y", "%d/%b/%Y", "%d-%m-%Y", "%d/%m/%Y", "%d %b %Y"]:
            try:
                date = datetime.strptime(raw_date.replace("/", "-"), fmt)
                break
            except Exception:
                continue
    if not date:
        date = datetime.utcnow()

    merchant = None
    m = re.search(MERCHANT_REGEX, text, flags=re.IGNORECASE)
    if m:
        merchant = m.group("merchant").strip().strip(".-")

    txn_ref = None
    r = re.search(REF_REGEX, text, flags=re.IGNORECASE)
    if r:
        txn_ref = r.group("txn_ref")

    if amount is None:
        return None

    return {
        "amount": amount,
        "currency": currency or "INR",
        "date": date,
        "merchant": merchant or "Unknown",
        "txn_ref": txn_ref,
        "raw_text": raw_text,
    }

