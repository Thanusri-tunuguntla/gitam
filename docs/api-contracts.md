# SwapCircle – Member 4 API & WebSocket Contracts

> **Scope:** Exchange Lifecycle, Handover, Private & Group Chat, Notifications, Ratings & Reviews, Disputes & Appeals, and Impact Tracker.
> **Aligned with:** `SWAPCIRCLE_doc.docx` (v1) and `SwapCircle Three-Way Exchange.pdf` (5-screen UI design).

---

## 1. Shared Status Enums

### `ExchangeStatus` (Backend State Machine – Section 10.1)
| Backend Status | UI Step (`ui_step` 1–4, PDF Page 4) | Meaning |
| :--- | :---: | :--- |
| `Proposed` | 1 | Cycle created from M3 match; awaiting initial review |
| `Awaiting participant acceptance` | 1 | Waiting for all participants to accept |
| `Awaiting owner availability confirmation` | 2 | All accepted; waiting for owners to confirm availability |
| `Reserved` | 2 | M2 atomic reservation locked (`confirmation_deadline` active) |
| `Ready for handover` | 2 | Chat open; participants coordinating meetup |
| `Handover in progress` | 3 | At least one handover/receipt confirmed |
| `Completed` | 4 | All handovers & receipts confirmed; ownership transferred |
| `Cancelled` | — | Rejected or cancelled before handover |
| `Expired` | — | 48-hour deadline passed before full confirmation |
| `Disputed` | — | Problem reported or partial handover failure |

### `AcceptanceStatus`
`pending` | `accepted` | `rejected`

### `DisputeStatus`
`open` | `awaiting_response` | `under_review` | `resolved` | `dismissed`

### `MisconductDecisionStatus`
`warning_issued` | `verified_exchange_misconduct` | `account_restricted` | `overturned`

---

## 2. Exchange Lifecycle Endpoints (`/api/exchanges`)

### `POST /api/exchanges/proposals`
Creates an exchange proposal from a Member 3 candidate cycle.
- **Request:**
```json
{
  "exchange_type": "three_way",
  "participants": [
    {
      "user_id": "uuid-you",
      "offered_item_id": "uuid-headphones",
      "received_item_id": "uuid-atomic-habits"
    },
    {
      "user_id": "uuid-kabir",
      "offered_item_id": "uuid-steel-bottle",
      "received_item_id": "uuid-headphones"
    },
    {
      "user_id": "uuid-meera",
      "offered_item_id": "uuid-atomic-habits",
      "received_item_id": "uuid-steel-bottle"
    }
  ]
}
```
- **Response (`201 Created`):**
```json
{
  "exchange_id": "uuid-exchange",
  "circle_code": "#1042",
  "exchange_type": "three_way",
  "exchange_status": "Awaiting participant acceptance",
  "ui_step": 1,
  "confirmation_deadline": "2026-12-21T09:30:00Z"
}
```

### `GET /api/exchanges/{exchange_id}`
Returns full exchange state for PDF Page 4 (`Exchange`) and Page 5 (`Circle complete`).
- **Response (`200 OK`):**
```json
{
  "exchange_id": "uuid-exchange",
  "circle_code": "#1042",
  "exchange_type": "three_way",
  "exchange_status": "Awaiting participant acceptance",
  "ui_step": 1,
  "confirmation_deadline": "2026-12-21T09:30:00Z",
  "conversation_id": "uuid-conv",
  "participants": [
    {
      "user_id": "uuid-you",
      "display_name": "You",
      "offered_item": { "item_id": "uuid-headphones", "item_name": "Wireless Headphones", "condition": 5 },
      "received_item": { "item_id": "uuid-atomic-habits", "item_name": "Atomic Habits", "condition": 3 },
      "acceptance_status": "pending",
      "availability_confirmation": false,
      "handover_confirmation": false,
      "receipt_confirmation": false
    }
  ]
}
```

### Action Endpoints (All require participant JWT)
- `POST /api/exchanges/{exchange_id}/accept` → marks caller `accepted` (and triggers M2 reservation once all confirm).
- `POST /api/exchanges/{exchange_id}/reject` → marks `Cancelled` and notifies participants.
- `POST /api/exchanges/{exchange_id}/confirm-availability` → item owner confirms item availability; triggers M2 atomic reservation when all confirm.
- `POST /api/exchanges/{exchange_id}/confirm-handover` → caller confirms handing over their `offered_item_id`.
- `POST /api/exchanges/{exchange_id}/confirm-receipt` → caller confirms receiving their `received_item_id`. When 100% of handover + receipt confirmations are complete, triggers M2 atomic ownership transfer and transitions to `Completed`.
- `POST /api/exchanges/{exchange_id}/cancel` (`{ "reason": "..." }`) → allowed pre-handover (releases reservations); mid-handover attempts route to `Disputed`.
- `GET /api/exchanges/history/me` → returns caller's `Completed`, `Cancelled`, `Expired`, and `Disputed` exchanges.

---

## 3. Private & Group Chat (`/api/conversations` & WebSocket)

- **Auto-Creation:** Created automatically when an exchange reaches `Awaiting owner availability confirmation` / `Reserved` (`private` for 2 participants, `group` for 3+).
- `GET /api/conversations` → list caller's conversations.
- `GET /api/conversations/{conversation_id}/messages?limit=50&offset=0` → paginated history (member-only).
- `POST /api/conversations/{conversation_id}/attachments` → multipart upload (`image/jpeg`, `image/png`, `image/webp`); returns `attachment_path`.

### WebSocket: `WS /ws/chat/{conversation_id}?token=<supabase_jwt>`
- **Client → Server:**
```json
{
  "type": "message.send",
  "message_text": "Hi both! I can hand over on Saturday afternoon.",
  "attachment_path": null
}
```
- **Server → Connected Members:**
```json
{
  "type": "message.new",
  "data": {
    "message_id": "uuid-msg",
    "conversation_id": "uuid-conv",
    "sender_id": "uuid-meera",
    "message_type": "text",
    "message_text": "Hi both! I can hand over on Saturday afternoon.",
    "attachment_path": null,
    "created_at": "2026-12-19T10:15:00Z"
  }
}
```

---

## 4. In-App Notifications (`/api/notifications`)

- `GET /api/notifications?unread_only=false`
- `PATCH /api/notifications/{notification_id}/read`
- `PATCH /api/notifications/read-all`

---

## 5. Ratings & Reviews (`/api/exchanges/{exchange_id}/reviews`, `/api/users/{user_id}/reviews`)

- **Eligibility:** `exchange_status == "Completed"` and both users are in `exchange_participants`. Unique per `(exchange_id, reviewer_id, reviewed_user_id)`.
- **`POST /api/exchanges/{exchange_id}/reviews`:**
```json
{
  "reviewed_user_id": "uuid-meera",
  "condition_accuracy_rating": 3,
  "communication_rating": 5,
  "reliability_rating": 5,
  "review_text": "Exactly as listed!"
}
```
*(Note: `condition_accuracy_rating` maps directly to PDF Page 5's 1–5 condition-match prompt; `communication_rating` and `reliability_rating` default to optional if omitted in the quick-rate flow.)*

---

## 6. Disputes, Misconduct & Appeals (`/api/disputes`, `/api/admin/disputes`)

- `POST /api/exchanges/{exchange_id}/disputes` (`dispute_category`, `description`)
- `POST /api/disputes/{dispute_id}/evidence` (private Supabase Storage attachment)
- `POST /api/disputes/{dispute_id}/respond` (reported user's explanation)
- `POST /api/admin/disputes/{dispute_id}/decision` (Admin only; optionally creates `misconduct_records` + logs to M2's `admin_audit_logs`)
- `POST /api/misconduct/{misconduct_id}/appeal` (`explanation`)
- `POST /api/admin/appeals/{appeal_id}/decision` (Admin only)

---

## 7. Impact Tracker (`/api/impact/summary`)

- **Response (`200 OK`, aligned with PDF Page 1 & Page 5):**
```json
{
  "user_impact": {
    "items_reused": 13,
    "circles_closed": 6,
    "estimated_co2_saved_kg": 190.0,
    "disclaimer": "CO₂ savings are estimates based on item categories, not measured facts."
  },
  "community_impact": {
    "total_completed_exchanges": 142,
    "total_items_reused": 389,
    "total_circular_exchanges": 98,
    "estimated_co2_saved_kg": 4120.5,
    "disclaimer": "CO₂ savings are estimates based on item categories, not measured facts."
  }
}
```
