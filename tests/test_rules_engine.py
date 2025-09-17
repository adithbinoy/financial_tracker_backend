from app.modules.rules_engine import apply_rules


def test_rules_immediate_by_category():
    txn = {"amount": 100.0, "category": "Rent"}
    rules = {"immediate_categories": ["Rent"]}
    assert apply_rules(txn, rules) == "immediate"


def test_rules_immediate_by_threshold():
    txn = {"amount": 2000.0, "category": "Food"}
    rules = {"immediate_threshold": 1500.0}
    assert apply_rules(txn, rules) == "immediate"


def test_rules_suppress():
    txn = {"amount": 100.0, "category": "Coffee"}
    rules = {"suppress_categories": ["Coffee"]}
    assert apply_rules(txn, rules) is None


def test_rules_default_daily():
    txn = {"amount": 100.0, "category": "Other"}
    rules = {}
    assert apply_rules(txn, rules) == "daily_summary"

