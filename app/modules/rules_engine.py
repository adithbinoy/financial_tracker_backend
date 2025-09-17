from typing import Dict, Optional


DEFAULT_MODE = "daily_summary"


def apply_rules(txn: Dict, user_rules: Dict) -> Optional[str]:
    # Example rules schema:
    # {
    #   "immediate_threshold": 1000.0,
    #   "immediate_categories": ["Rent", "Utilities"],
    #   "suppress_categories": ["Coffee"],
    # }
    amount = float(txn.get("amount") or 0.0)
    category = txn.get("category") or "Uncategorized"

    if user_rules.get("suppress_categories") and category in user_rules["suppress_categories"]:
        return None

    if user_rules.get("immediate_categories") and category in user_rules["immediate_categories"]:
        return "immediate"

    if user_rules.get("immediate_threshold") and amount >= float(user_rules["immediate_threshold"]):
        return "immediate"

    return DEFAULT_MODE

