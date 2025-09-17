from datetime import datetime

from app.modules import db_manager


def test_save_and_get_transactions():
    user_id = 10
    txn_id = db_manager.save_transaction({
        "user_id": user_id,
        "merchant": "Amazon",
        "amount": 999.0,
        "currency": "INR",
        "date": datetime(2025, 9, 10, 12, 0, 0),
        "txn_ref": "AMZ-1",
        "raw_text": "purchase",
        "category": "Shopping",
        "confidence": 0.9,
    })
    assert txn_id > 0

    txns = db_manager.get_transactions(user_id, {})
    assert any(t["merchant"] == "Amazon" for t in txns)


def test_category_mapping_and_totals():
    user_id = 11
    db_manager.save_category_mapping(user_id, "BMTC BUS", "Transport")
    assert db_manager.get_category_mapping(user_id, "BMTC BUS") == "Transport"

    db_manager.save_transaction({
        "user_id": user_id,
        "merchant": "BMTC BUS",
        "amount": 50.0,
        "currency": "INR",
        "date": datetime(2025, 9, 11, 9, 0, 0),
        "txn_ref": "B-1",
        "raw_text": "bmtc",
        "category": "Transport",
    })

    summary = db_manager.get_category_totals(user_id)
    assert summary["category_totals"]["Transport"] >= 50.0

