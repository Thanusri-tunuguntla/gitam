from uuid import UUID
from fastapi import APIRouter, HTTPException, status
from app.database.schemas.exchange_schemas import ReviewCreate

router = APIRouter(tags=["Reviews"])


@router.post("/api/exchanges/{exchange_id}/reviews", status_code=status.HTTP_201_CREATED)
async def submit_review(exchange_id: UUID, payload: ReviewCreate):
    """
    Submit a post-completion review for another participant in a Completed exchange.
    Enforces unique (exchange_id, reviewer_id, reviewed_user_id).
    """
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Pending DB wiring")


@router.get("/api/users/{user_id}/reviews")
async def get_user_reviews(user_id: UUID):
    """Return verified reviews and average ratings (separate from misconduct records)."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Pending DB wiring")
