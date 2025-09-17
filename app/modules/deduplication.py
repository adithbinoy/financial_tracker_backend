import hashlib
import time
from typing import Dict, Tuple

# Simple in-memory cache: key -> (hash, expiry_epoch)
_DUP_CACHE: Dict[str, float] = {}
_TTL_SECONDS = 60 * 60  # 1 hour short-term dedupe


def _make_key(merchant: str, amount: float, txn_ref: str | None, date_iso: str) -> str:
    base = f"{merchant}|{amount:.2f}|{txn_ref or ''}|{date_iso}"
    return hashlib.sha256(base.encode()).hexdigest()


def is_duplicate(txn: Dict) -> bool:
    merchant = (txn.get("merchant") or "").strip().lower()
    amount = float(txn.get("amount") or 0.0)
    date = txn.get("date")
    txn_ref = txn.get("txn_ref")

    if not date:
        return False

    # bucket to minute granularity to avoid millisecond differences
    date_iso = getattr(date, "strftime", lambda x: str(date))("%Y-%m-%dT%H:%M")
    key = _make_key(merchant, amount, txn_ref, date_iso)

    now = time.time()
    # purge expired
    expired = [k for k, exp in _DUP_CACHE.items() if exp < now]
    for k in expired:
        _DUP_CACHE.pop(k, None)

    if key in _DUP_CACHE:
        return True

    _DUP_CACHE[key] = now + _TTL_SECONDS
    return False

