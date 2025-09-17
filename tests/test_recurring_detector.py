from datetime import datetime, timedelta

from app.modules import db_manager
from app.modules.recurring_detector import detect_recurring


def test_detect_recurring_true(tmp_path):
    user_id = 1
    # Insert three rent transactions roughly monthly
    for d in [
        datetime(2025, 6, 1),
        datetime(2025, 7, 1),
        datetime(2025, 8, 1),
    ]:
        db_manager.save_transaction({
            "user_id": user_id,
            "merchant": "House Rent",
            "amount": 15000.0,
            "currency": "INR",
            "date": d,
            "txn_ref": f"R-{d.month}",
            "raw_text": "rent",
            "category": "Rent",
            "confidence": 0.9,
        })
    assert detect_recurring(user_id, {"merchant": "House Rent"}) is True


def test_detect_recurring_false():
    user_id = 2
    db_manager.save_transaction({
        "user_id": user_id,
        "merchant": "Cafe",
        "amount": 200.0,
        "currency": "INR",
        "date": datetime(2025, 8, 2),
        "txn_ref": "C-1",
        "raw_text": "coffee",
    })
    assert detect_recurring(user_id, {"merchant": "Cafe"}) is False

