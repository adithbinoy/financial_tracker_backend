def normalize_merchant(merchant: str) -> str:
    return (merchant or "").strip().lower()

