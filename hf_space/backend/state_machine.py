TRANSITIONS = {
    "REQUESTED": "LABEL_ISSUED",
    "LABEL_ISSUED": "ITEM_RECEIVED",
    "ITEM_RECEIVED": "REFUND_INITIATED",
    "REFUND_INITIATED": "REFUND_COMPLETED",
}

def next_state(current: str) -> str:
    if current not in TRANSITIONS:
        raise ValueError(f"Cannot advance from {current}")
    return TRANSITIONS[current]

def validate_advance(current: str) -> None:
    next_state(current)  # raises if terminal