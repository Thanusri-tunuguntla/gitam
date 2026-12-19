import sys
from pathlib import Path
import pytest

# Allow running pytest directly from workspace root or backend/
BACKEND_DIR = Path(__file__).resolve().parents[2]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.database.schemas.exchange_schemas import ExchangeStatus
from app.services.exchange_state import (
    InvalidExchangeTransitionError,
    get_ui_step,
    validate_transition,
)


def test_happy_path_three_way_transitions():
    steps = [
        ExchangeStatus.PROPOSED,
        ExchangeStatus.AWAITING_ACCEPTANCE,
        ExchangeStatus.AWAITING_AVAILABILITY,
        ExchangeStatus.RESERVED,
        ExchangeStatus.READY_FOR_HANDOVER,
        ExchangeStatus.HANDOVER_IN_PROGRESS,
        ExchangeStatus.COMPLETED,
    ]
    for current, nxt in zip(steps, steps[1:]):
        validate_transition(current, nxt)


def test_mid_handover_cannot_cancel_directly():
    with pytest.raises(InvalidExchangeTransitionError):
        validate_transition(ExchangeStatus.HANDOVER_IN_PROGRESS, ExchangeStatus.CANCELLED)

    # Must route to DISPUTED instead so items remain locked.
    validate_transition(ExchangeStatus.HANDOVER_IN_PROGRESS, ExchangeStatus.DISPUTED)


def test_completed_is_terminal():
    with pytest.raises(InvalidExchangeTransitionError):
        validate_transition(ExchangeStatus.COMPLETED, ExchangeStatus.CANCELLED)


def test_ui_step_mapping_matches_pdf_page_4():
    assert get_ui_step(ExchangeStatus.AWAITING_ACCEPTANCE) == 1
    assert get_ui_step(ExchangeStatus.READY_FOR_HANDOVER) == 2
    assert get_ui_step(ExchangeStatus.HANDOVER_IN_PROGRESS) == 3
    assert get_ui_step(ExchangeStatus.COMPLETED) == 4
    assert get_ui_step(ExchangeStatus.CANCELLED) is None
