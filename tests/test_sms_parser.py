import pytest
from datetime import datetime

from app.modules.sms_parser import parse_sms


def test_parse_bmtc_bus():
    sms = "INR 45.00 paid at BMTC BUS on 2025-09-10 Ref: TXN123"
    r = parse_sms(sms)
    assert r is not None
    assert r["amount"] == 45.0
    assert r["currency"] == "INR"
    assert r["merchant"].lower().startswith("bmtc")
    assert r["txn_ref"] == "TXN123"


def test_parse_rent():
    sms = "Rs. 15000 transferred to John Rent on 10-09-2025 Txn: ABC999"
    r = parse_sms(sms)
    assert r is not None
    assert r["amount"] == 15000.0
    assert r["currency"] == "INR"
    assert "rent" in r["raw_text"].lower()


def test_parse_breakfast():
    sms = "₹250 spent at Starbucks Breakfast 2025-09-10"
    r = parse_sms(sms)
    assert r is not None
    assert r["amount"] == 250.0
    assert r["currency"] == "INR"


def test_ignore_otp():
    sms = "Your OTP is 123456 for login"
    assert parse_sms(sms) is None

