from datetime import datetime, timezone
from typing import Iterable, Optional
from uuid import UUID, uuid4
from app.websocket.connection_manager import manager


async def notify_user(
    user_id: UUID,
    notification_type: str,
    content: str,
    db=None,
) -> dict:
    """
    Persist an in-app notification and push it over WebSocket if the user is online.
    Called by Member 2 (listings/verification), Member 3 (wishlist matches), and Member 4.
    """
    record = {
        "notification_id": str(uuid4()),
        "user_id": str(user_id),
        "notification_type": notification_type,
        "content": content,
        "is_read": False,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    # TODO(Member 2): Persist `record` into the `notifications` PostgreSQL table when `db` is wired.

    await manager.push_to_user(user_id, {"type": "notification.new", "data": record})
    return record


async def notify_many(
    user_ids: Iterable[UUID],
    notification_type: str,
    content: str,
    db=None,
) -> list[dict]:
    """Send the same notification to multiple participants (e.g., all members of a circle)."""
    results = []
    for uid in user_ids:
        results.append(await notify_user(uid, notification_type, content, db=db))
    return results
