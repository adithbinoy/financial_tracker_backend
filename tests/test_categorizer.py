from app.modules.categorizer import categorize_transaction, AI_CLASSIFIER


def test_rule_based_mapping():
    txn = {"merchant": "BMTC Bus", "amount": 45.0}
    out = categorize_transaction(txn.copy())
    assert out["category"] == "Transport"
    assert out["confidence"] >= 0.9


def test_ai_stub(monkeypatch):
    def fake_ai(t):
        return ("Food", 0.88)

    import app.modules.categorizer as cat
    monkeypatch.setattr(cat, "AI_CLASSIFIER", fake_ai)

    txn = {"merchant": "Some Merchant", "amount": 100.0}
    out = cat.categorize_transaction(txn.copy())
    assert out["category"] == "Food"
    assert out["confidence"] == 0.88

