from app.refund_calc import compute_refund

def test_defective_full_refund():
    assert compute_refund("DEFECTIVE", 100.0, 2) == 200.0

def test_wrong_item_full_refund():
    assert compute_refund("WRONG_ITEM", 50.0, 1) == 50.0

def test_changed_mind_restocking_fee():
    # 10% restocking fee
    assert compute_refund("CHANGED_MIND", 100.0, 1) == 90.0

def test_size_issue_restocking_fee():
    assert compute_refund("SIZE_ISSUE", 200.0, 2) == 360.0  # 400 * 0.9

def test_partial_quantity():
    assert compute_refund("DEFECTIVE", 25.0, 3) == 75.0