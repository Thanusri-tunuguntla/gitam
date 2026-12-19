from datetime import datetime
from enum import Enum
from typing import List, Optional
from uuid import UUID
from pydantic import BaseModel, Field


class ExchangeStatus(str, Enum):
    """Canonical 10-state exchange lifecycle from Section 10.1."""

    PROPOSED = "Proposed"
    AWAITING_ACCEPTANCE = "Awaiting participant acceptance"
    AWAITING_AVAILABILITY = "Awaiting owner availability confirmation"
    RESERVED = "Reserved"
    READY_FOR_HANDOVER = "Ready for handover"
    HANDOVER_IN_PROGRESS = "Handover in progress"
    COMPLETED = "Completed"
    CANCELLED = "Cancelled"
    EXPIRED = "Expired"
    DISPUTED = "Disputed"


class AcceptanceStatus(str, Enum):
    PENDING = "pending"
    ACCEPTED = "accepted"
    REJECTED = "rejected"


class DisputeStatus(str, Enum):
    OPEN = "open"
    AWAITING_RESPONSE = "awaiting_response"
    UNDER_REVIEW = "under_review"
    RESOLVED = "resolved"
    DISMISSED = "dismissed"


class MisconductDecisionStatus(str, Enum):
    WARNING_ISSUED = "warning_issued"
    VERIFIED_MISCONDUCT = "verified_exchange_misconduct"
    ACCOUNT_RESTRICTED = "account_restricted"
    OVERTURNED = "overturned"


class CycleParticipantInput(BaseModel):
    user_id: UUID
    offered_item_id: UUID
    received_item_id: UUID


class ExchangeProposalCreate(BaseModel):
    exchange_type: str = Field(..., description="two_way, three_way, or extended")
    participants: List[CycleParticipantInput] = Field(..., min_length=2)


class CancelExchangeRequest(BaseModel):
    reason: str = Field(..., min_length=3, max_length=500)


class ParticipantItemSummary(BaseModel):
    item_id: UUID
    item_name: str
    condition: int = Field(..., ge=1, le=5)


class ExchangeParticipantOut(BaseModel):
    user_id: UUID
    display_name: str
    offered_item: ParticipantItemSummary
    received_item: ParticipantItemSummary
    acceptance_status: AcceptanceStatus
    availability_confirmation: bool
    handover_confirmation: bool
    receipt_confirmation: bool


class ExchangeDetailOut(BaseModel):
    exchange_id: UUID
    circle_code: str
    exchange_type: str
    exchange_status: ExchangeStatus
    ui_step: Optional[int] = Field(None, ge=1, le=4)
    confirmation_deadline: datetime
    conversation_id: Optional[UUID] = None
    participants: List[ExchangeParticipantOut]


class ReviewCreate(BaseModel):
    reviewed_user_id: UUID
    condition_accuracy_rating: int = Field(..., ge=1, le=5)
    communication_rating: Optional[int] = Field(None, ge=1, le=5)
    reliability_rating: Optional[int] = Field(None, ge=1, le=5)
    review_text: Optional[str] = Field(None, max_length=1000)


class DisputeCreate(BaseModel):
    reported_user_id: UUID
    dispute_category: str = Field(..., min_length=2, max_length=100)
    description: str = Field(..., min_length=10, max_length=2000)


class DisputeResponseCreate(BaseModel):
    explanation: str = Field(..., min_length=10, max_length=2000)


class AppealCreate(BaseModel):
    explanation: str = Field(..., min_length=10, max_length=2000)


class ImpactMetricsOut(BaseModel):
    items_reused: int
    circles_closed: int
    estimated_co2_saved_kg: float
    disclaimer: str = "CO₂ savings are estimates based on item categories, not measured facts."
