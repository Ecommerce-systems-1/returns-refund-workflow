import pytest
from app.state_machine import TRANSITIONS, next_state, validate_advance

def test_transitions_chain():
    chain = ["REQUESTED","LABEL_ISSUED","ITEM_RECEIVED","REFUND_INITIATED","REFUND_COMPLETED"]
    for i in range(len(chain)-1):
        assert TRANSITIONS[chain[i]] == chain[i+1]

def test_next_state_valid():
    assert next_state("REQUESTED") == "LABEL_ISSUED"
    assert next_state("LABEL_ISSUED") == "ITEM_RECEIVED"

def test_next_state_terminal_raises():
    with pytest.raises(ValueError, match="Cannot advance"):
        next_state("REFUND_COMPLETED")

def test_validate_advance_ok():
    validate_advance("REQUESTED")  # no exception

def test_validate_advance_terminal_raises():
    with pytest.raises(ValueError):
        validate_advance("REFUND_COMPLETED")