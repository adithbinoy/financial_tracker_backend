from typing import Dict


def send_notification(txn: Dict, mode: str):
    mode = (mode or "").lower()
    if mode not in {"immediate", "daily_summary"}:
        mode = "daily_summary"
    print(f"[NOTIFY::{mode}] {txn.get('merchant')} {txn.get('amount')} {txn.get('currency')} category={txn.get('category')} conf={txn.get('confidence')}")

