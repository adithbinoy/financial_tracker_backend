from fastapi import APIRouter, HTTPException, Query
from typing import Optional, Dict, Any

from ..modules.sms_parser import parse_sms
from ..modules.deduplication import is_duplicate
from ..modules.categorizer import categorize_transaction
from ..modules.recurring_detector import detect_recurring
from ..modules.rules_engine import apply_rules
from ..modules.notifier import send_notification
from ..modules.db_manager import save_transaction, get_transactions, save_category_mapping
from ..models.schemas import TransactionIn, TransactionOut, TransactionsQuery, CategoryUpdateIn, RulesIn

router = APIRouter(prefix="/api", tags=["transactions"]) 


@router.post("/transactions/sms", response_model=TransactionOut)
def ingest_sms(payload: TransactionIn):
    parsed = parse_sms(payload.raw_text)
    if not parsed:
        raise HTTPException(status_code=400, detail="SMS could not be parsed")

    transaction = {
        **parsed,
        "user_id": payload.user_id,
    }

    if is_duplicate(transaction):
        raise HTTPException(status_code=409, detail="Duplicate transaction")

    categorized = categorize_transaction(transaction)

    mode = apply_rules(categorized, payload.user_rules or {})

    if mode:
        send_notification(categorized, mode)

    save_transaction(categorized)

    return TransactionOut(**categorized)


@router.get("/transactions", response_model=list[TransactionOut])
def list_transactions(user_id: int = Query(...), start_date: Optional[str] = None, end_date: Optional[str] = None, category: Optional[str] = None):
    filters: Dict[str, Any] = {}
    if start_date:
        filters["start_date"] = start_date
    if end_date:
        filters["end_date"] = end_date
    if category:
        filters["category"] = category
    results = get_transactions(user_id, filters)
    return [TransactionOut(**r) for r in results]


@router.post("/transactions/{txn_id}/category")
def update_category(txn_id: int, payload: CategoryUpdateIn):
    save_category_mapping(payload.user_id, payload.merchant, payload.category)
    return {"status": "ok"}


@router.post("/rules")
def save_rules(payload: RulesIn):
    # Placeholder: rules are stored in memory by db_manager for now
    from ..modules.db_manager import save_user_rules
    save_user_rules(payload.user_id, payload.rules)
    return {"status": "ok"}


@router.get("/dashboard/summary")
def dashboard_summary(user_id: int = Query(...)):
    from ..modules.db_manager import get_category_totals
    return get_category_totals(user_id)

