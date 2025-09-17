import math
import re
from typing import Dict, Tuple, List

_QUICK_RULES = {
    "uber": "Transport",
    "ola": "Transport",
    "bmtc": "Transport",
    "bus": "Transport",
    "metro": "Transport",
    "swiggy": "Food",
    "zomato": "Food",
    "dominos": "Food",
    "mcdonald": "Food",
    "starbucks": "Coffee",
    "rent": "Rent",
    "electricity": "Utilities",
    "amazon": "Shopping",
    "flipkart": "Shopping",
    "grocery": "Groceries",
    "bigbasket": "Groceries",
    "medical": "Healthcare",
}

_CATEGORY_EMBEDDINGS = {
    "Food": [1.0, 0.0, 0.0],
    "Transport": [0.0, 1.0, 0.0],
    "Shopping": [0.2, 0.2, 0.6],
    "Groceries": [0.6, 0.2, 0.2],
    "Utilities": [0.1, 0.7, 0.2],
    "Healthcare": [0.3, 0.1, 0.6],
    "Rent": [0.0, 0.4, 0.6],
    "Coffee": [0.8, 0.1, 0.1],
}

_WORD_EMBED = {
    "food": [1.0, 0.0, 0.0],
    "eat": [1.0, 0.0, 0.0],
    "bus": [0.0, 1.0, 0.0],
    "metro": [0.0, 1.0, 0.0],
    "rent": [0.0, 0.4, 0.6],
    "shop": [0.2, 0.2, 0.6],
    "grocery": [0.6, 0.2, 0.2],
    "coffee": [0.8, 0.1, 0.1],
}


def _normalize(text: str) -> str:
    return re.sub(r"[^a-z0-9 ]", " ", (text or "").lower()).strip()


def _cosine(a: List[float], b: List[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


def _sentence_embedding(text: str) -> List[float]:
    words = _normalize(text).split()
    if not words:
        return [0.0, 0.0, 0.0]
    acc = [0.0, 0.0, 0.0]
    count = 0
    for w in words:
        vec = _WORD_EMBED.get(w)
        if vec:
            acc = [a + v for a, v in zip(acc, vec)]
            count += 1
    if count == 0:
        return [0.0, 0.0, 0.0]
    return [a / count for a in acc]


# AI classifier stub (mockable)
AI_CLASSIFIER = None  # set to callable(txn)->(category, confidence)


def categorize_transaction(txn: Dict) -> Dict:
    merchant = _normalize(txn.get("merchant") or "")

    # 1) User mapping can be integrated via db_manager externally; here we just do rule map
    for key, cat in _QUICK_RULES.items():
        if key in merchant:
            txn["category"] = cat
            txn["confidence"] = 0.95
            return txn

    # 2) Embedding similarity
    sent_vec = _sentence_embedding(merchant)
    best_cat = None
    best_score = 0.0
    for cat, vec in _CATEGORY_EMBEDDINGS.items():
        score = _cosine(sent_vec, vec)
        if score > best_score:
            best_score = score
            best_cat = cat

    if best_cat and best_score > 0.4:
        txn["category"] = best_cat
        txn["confidence"] = round(0.6 + 0.4 * best_score, 2)
        return txn

    # 3) AI stub
    if AI_CLASSIFIER:
        cat, conf = AI_CLASSIFIER(txn)
        txn["category"] = cat
        txn["confidence"] = conf
        return txn

    txn["category"] = "Uncategorized"
    txn["confidence"] = 0.3
    return txn

