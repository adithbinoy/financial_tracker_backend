from app.modules.notifier import send_notification


def test_notifier_capsys(capsys):
    txn = {"merchant": "Cafe", "amount": 120.0, "currency": "INR", "category": "Coffee", "confidence": 0.9}
    send_notification(txn, "immediate")
    captured = capsys.readouterr()
    assert "[NOTIFY::immediate]" in captured.out

