from typing import Dict, Optional, Set
from app.database.schemas.exchange_schemas import ExchangeStatus

# Valid state transitions for the SwapCircle exchange lifecycle.
ALLOWED_TRANSITIONS: Dict[ExchangeStatus, Set[ExchangeStatus]] = {
    ExchangeStatus.PROPOSED: {
        ExchangeStatus.AWAITING_ACCEPTANCE,
        ExchangeStatus.CANCELLED,
        ExchangeStatus.EXPIRED,
    },
    ExchangeStatus.AWAITING_ACCEPTANCE: {
        ExchangeStatus.AWAITING_AVAILABILITY,
        ExchangeStatus.CANCELLED,
        ExchangeStatus.EXPIRED,
    },
    ExchangeStatus.AWAITING_AVAILABILITY: {
        ExchangeStatus.RESERVED,
        ExchangeStatus.CANCELLED,
        ExchangeStatus.EXPIRED,
    },
    ExchangeStatus.RESERVED: {
        ExchangeStatus.READY_FOR_HANDOVER,
        ExchangeStatus.CANCELLED,
        ExchangeStatus.EXPIRED,
        ExchangeStatus.DISPUTED,
    },
    ExchangeStatus.READY_FOR_HANDOVER: {
        ExchangeStatus.HANDOVER_IN_PROGRESS,
        ExchangeStatus.CANCELLED,
        ExchangeStatus.DISPUTED,
    },
    ExchangeStatus.HANDOVER_IN_PROGRESS: {
        ExchangeStatus.COMPLETED,
        # Mid-handover cancellations must route to DISPUTED rather than releasing items.
        ExchangeStatus.DISPUTED,
    },
    ExchangeStatus.DISPUTED: {
        ExchangeStatus.COMPLETED,
        ExchangeStatus.CANCELLED,
    },
    ExchangeStatus.COMPLETED: set(),
    ExchangeStatus.CANCELLED: set(),
    ExchangeStatus.EXPIRED: set(),
}

# Maps the 10-state backend lifecycle to the 4-step UI stepper in PDF Page 4.
_UI_STEP_MAP: Dict[ExchangeStatus, int] = {
    ExchangeStatus.PROPOSED: 1,
    ExchangeStatus.AWAITING_ACCEPTANCE: 1,
    ExchangeStatus.AWAITING_AVAILABILITY: 2,
    ExchangeStatus.RESERVED: 2,
    ExchangeStatus.READY_FOR_HANDOVER: 2,
    ExchangeStatus.HANDOVER_IN_PROGRESS: 3,
    ExchangeStatus.COMPLETED: 4,
}


class InvalidExchangeTransitionError(ValueError):
    """Raised when an exchange state transition violates lifecycle rules."""


def validate_transition(current: ExchangeStatus, target: ExchangeStatus) -> None:
    """Ensure transition from current -> target is permitted."""
    if target not in ALLOWED_TRANSITIONS.get(current, set()):
        raise InvalidExchangeTransitionError(
            f"Cannot transition exchange from '{current.value}' to '{target.value}'."
        )


def get_ui_step(status: ExchangeStatus) -> Optional[int]:
    """Return 1..4 for active/completed stepper states, or None for terminal off-ramps."""
    return _UI_STEP_MAP.get(status)
