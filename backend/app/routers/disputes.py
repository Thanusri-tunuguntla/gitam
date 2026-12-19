from uuid import UUID
from fastapi import APIRouter, HTTPException, status
from app.database.schemas.exchange_schemas import (
    AppealCreate,
    DisputeCreate,
    DisputeResponseCreate,
)

router = APIRouter(tags=["Disputes & Misconduct"])


@router.post("/api/exchanges/{exchange_id}/disputes", status_code=status.HTTP_201_CREATED)
async def create_dispute(exchange_id: UUID, payload: DisputeCreate):
    """File an exchange dispute and notify involved participants."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Pending DB wiring")


@router.post("/api/disputes/{dispute_id}/respond")
async def respond_to_dispute(dispute_id: UUID, payload: DisputeResponseCreate):
    """Allow the reported user to submit their explanation."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Pending DB wiring")


@router.post("/api/admin/disputes/{dispute_id}/decision")
async def decide_dispute(dispute_id: UUID):
    """Admin-only: resolve dispute, optionally create verified misconduct record + audit log."""
    # TODO(Member 2): Enforce Depends(require_admin) and write to admin_audit_logs.
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Pending DB wiring")


@router.post("/api/misconduct/{misconduct_id}/appeal", status_code=status.HTTP_201_CREATED)
async def submit_appeal(misconduct_id: UUID, payload: AppealCreate):
    """Allow an affected user to appeal a verified misconduct decision."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Pending DB wiring")


@router.post("/api/admin/appeals/{appeal_id}/decision")
async def decide_appeal(appeal_id: UUID):
    """Admin-only: uphold or overturn an appeal and record audit log."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Pending DB wiring")
