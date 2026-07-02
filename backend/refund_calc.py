RESTOCKING_FEE_REASONS = {"CHANGED_MIND", "SIZE_ISSUE"}
RESTOCKING_FEE_RATE = 0.10

def compute_refund(reason: str, unit_price: float, quantity: int) -> float:
    gross = unit_price * quantity
    if reason in RESTOCKING_FEE_REASONS:
        return round(gross * (1 - RESTOCKING_FEE_RATE), 2)
    return round(gross, 2)