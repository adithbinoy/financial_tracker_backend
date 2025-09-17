from datetime import datetime, timedelta
from typing import Dict

from . import db_manager


WINDOW_DAYS = 120


def detect_recurring(user_id: int, txn: Dict) -> bool:
    merchant = (txn.get("merchant") or "").lower()
    if not merchant:
        return False

    since = datetime.utcnow() - timedelta(days=WINDOW_DAYS)
    recent = db_manager.get_transactions(user_id, {"start_date": since.strftime("%Y-%m-%d")})
    dates = [t["date"] for t in recent if (t.get("merchant") or "").lower() == merchant]
    if len(dates) < 2:
        return False

    dates = sorted(dates)
    intervals = [(b - a).days for a, b in zip(dates[:-1], dates[1:])]
    if not intervals:
        return False

    avg = sum(intervals) / len(intervals)
    # consider recurring if roughly monthly (+/- 5 days)
    return abs(avg - 30) <= 5

