from datetime import datetime

from app.modules.deduplication import is_duplicate


def test_deduplication_basic():
    txn = {
        "merchant": "Swiggy",
        "amount": 300.0,
        "txn_ref": "X1",
        "date": datetime(2025, 9, 10, 10, 5, 1),
    }
    assert is_duplicate(txn) is False
    # same minute should flag duplicate
    assert is_duplicate(txn) is True


def test_deduplication_different_minute():
    txn1 = {
        "merchant": "Swiggy",
        "amount": 300.0,
        "txn_ref": "X2",
        "date": datetime(2025, 9, 10, 10, 5, 1),
    }
    txn2 = {
        "merchant": "Swiggy",
        "amount": 300.0,
        "txn_ref": "X2",
        "date": datetime(2025, 9, 10, 10, 6, 1),
    }
    is_duplicate(txn1)
    assert is_duplicate(txn2) is False

