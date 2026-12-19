from uuid import UUID
from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect, status
from app.websocket.connection_manager import manager

router = APIRouter(tags=["Notifications"])


@router.get("/api/notifications")
async def list_notifications(unread_only: bool = False):
    """Return in-app notifications for the authenticated user."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Pending DB wiring")


@router.patch("/api/notifications/{notification_id}/read")
async def mark_notification_read(notification_id: UUID):
    """Mark a single notification as read."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Pending DB wiring")


@router.patch("/api/notifications/read-all")
async def mark_all_notifications_read():
    """Mark all notifications for the authenticated user as read."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Pending DB wiring")


@router.websocket("/ws/notifications/{user_id}")
async def notifications_websocket(websocket: WebSocket, user_id: UUID):
    """Real-time notification push channel for a connected user."""
    # TODO(Member 2): Validate Supabase JWT matches `user_id` before accept().
    await manager.connect_user_notifications(user_id, websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect_user_notifications(user_id, websocket)
