from __future__ import annotations
from typing import Dict, Any, List, Optional
from datetime import datetime

from ..models.schemas import SessionLocal, Transaction, User, MerchantMapping

_USER_RULES: Dict[int, Dict[str, Any]] = {}


def _ensure_user(user_id: int):
    with SessionLocal() as session:
        user = session.get(User, user_id)
        if not user:
            user = User(id=user_id, email=f"user{user_id}@example.com")
            session.add(user)
            session.commit()


def save_transaction(txn: Dict) -> int:
    _ensure_user(int(txn["user_id"]))
    with SessionLocal() as session:
        db_txn = Transaction(
            user_id=int(txn["user_id"]),
            merchant=str(txn.get("merchant") or "Unknown"),
            amount=float(txn.get("amount") or 0.0),
            currency=str(txn.get("currency") or "INR"),
            date=txn.get("date") or datetime.utcnow(),
            txn_ref=txn.get("txn_ref"),
            raw_text=str(txn.get("raw_text") or ""),
            category=txn.get("category"),
            confidence=float(txn.get("confidence") or 0.0),
        )
        session.add(db_txn)
        session.commit()
        txn_id = db_txn.id
        return txn_id


def get_transactions(user_id: int, filters: Dict[str, Any]) -> List[Dict[str, Any]]:
    with SessionLocal() as session:
        query = session.query(Transaction).filter(Transaction.user_id == int(user_id))
        if filters.get("start_date"):
            try:
                start = datetime.fromisoformat(str(filters["start_date"]))
                query = query.filter(Transaction.date >= start)
            except Exception:
                pass
        if filters.get("end_date"):
            try:
                end = datetime.fromisoformat(str(filters["end_date"]))
                query = query.filter(Transaction.date <= end)
            except Exception:
                pass
        if filters.get("category"):
            query = query.filter(Transaction.category == str(filters["category"]))
        query = query.order_by(Transaction.date.desc())
        rows = query.all()
        return [
            {
                "id": r.id,
                "user_id": r.user_id,
                "merchant": r.merchant,
                "amount": r.amount,
                "currency": r.currency,
                "date": r.date,
                "txn_ref": r.txn_ref,
                "raw_text": r.raw_text,
                "category": r.category,
                "confidence": r.confidence,
            }
            for r in rows
        ]


def save_category_mapping(user_id: int, merchant: str, category: str):
    _ensure_user(int(user_id))
    merchant = (merchant or "").strip()
    with SessionLocal() as session:
        existing = (
            session.query(MerchantMapping)
            .filter(MerchantMapping.user_id == int(user_id), MerchantMapping.merchant == merchant)
            .one_or_none()
        )
        if existing:
            existing.category = category
        else:
            session.add(MerchantMapping(user_id=int(user_id), merchant=merchant, category=category))
        session.commit()


def get_category_mapping(user_id: int, merchant: str) -> Optional[str]:
    merchant = (merchant or "").strip()
    with SessionLocal() as session:
        mm = (
            session.query(MerchantMapping)
            .filter(MerchantMapping.user_id == int(user_id), MerchantMapping.merchant == merchant)
            .one_or_none()
        )
        return mm.category if mm else None


def save_user_rules(user_id: int, rules: Dict[str, Any]):
    _USER_RULES[int(user_id)] = dict(rules or {})


def get_user_rules(user_id: int) -> Dict[str, Any]:
    return _USER_RULES.get(int(user_id), {})


def get_category_totals(user_id: int) -> Dict[str, Any]:
    with SessionLocal() as session:
        rows = (
            session.query(Transaction.category, Transaction.amount)
            .filter(Transaction.user_id == int(user_id))
            .all()
        )
        totals: Dict[str, float] = {}
        for cat, amt in rows:
            key = cat or "Uncategorized"
            totals[key] = totals.get(key, 0.0) + float(amt or 0.0)
    return {"user_id": int(user_id), "category_totals": totals}

