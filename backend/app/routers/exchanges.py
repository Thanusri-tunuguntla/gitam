from uuid import UUID
from fastapi import APIRouter, HTTPException, status
from app.database.schemas.exchange_schemas import (
    CancelExchangeRequest,
    ExchangeProposalCreate,
    ImpactMetricsOut,
)

router = APIRouter(prefix="/api/exchanges", tags=["Exchanges"])


@router.post("/proposals", status_code=status.HTTP_201_CREATED)
async def create_exchange_proposal(payload: ExchangeProposalCreate):
    """Create an exchange proposal from a Member 3 candidate cycle."""
    # TODO(Member 2): Inject current_user via Depends(get_current_user) and DB session.
    # TODO(Member 4): Validate caller is in payload.participants, persist cycle + participants,
    # set confirmation_deadline = now + 48h, and notify all participants.
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Pending DB wiring")


@router.get("/{exchange_id}")
async def get_exchange_details(exchange_id: UUID):
    """Return full exchange state, participants, deadline, and ui_step (1..4)."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Pending DB wiring")


@router.post("/{exchange_id}/accept")
async def accept_exchange(exchange_id: UUID):
    """Participant accepts the proposed exchange."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Pending DB wiring")


@router.post("/{exchange_id}/reject")
async def reject_exchange(exchange_id: UUID):
    """Participant rejects the proposal, cancelling it for the cycle."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Pending DB wiring")


@router.post("/{exchange_id}/confirm-availability")
async def confirm_item_availability(exchange_id: UUID):
    """Owner confirms their offered item is still available; triggers M2 reservation when all confirm."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Pending DB wiring")


@router.post("/{exchange_id}/confirm-handover")
async def confirm_handover(exchange_id: UUID):
    """Participant confirms handing over their offered item."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Pending DB wiring")


@router.post("/{exchange_id}/confirm-receipt")
async def confirm_receipt(exchange_id: UUID):
    """Participant confirms receiving their expected item; triggers M2 atomic transfer when all confirm."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Pending DB wiring")


@router.post("/{exchange_id}/cancel")
async def cancel_exchange(exchange_id: UUID, payload: CancelExchangeRequest):
    """Cancel exchange pre-handover (releases reservations) or route mid-handover to Disputed."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Pending DB wiring")


@router.get("/history/me")
async def get_my_exchange_history():
    """Return caller's completed, cancelled, expired, and disputed exchanges."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Pending DB wiring")


@router.get("/impact/summary", response_model=dict)
async def get_impact_summary():
    """Return user and community reuse impact metrics (CO2 values are category-based estimates)."""
    # TODO(Member 4): Replace with live DB aggregation from Completed exchanges & item categories.
    return {
        "user_impact": ImpactMetricsOut(items_reused=0, circles_closed=0, estimated_co2_saved_kg=0.0),
        "community_impact": ImpactMetricsOut(items_reused=0, circles_closed=0, estimated_co2_saved_kg=0.0),
    }
