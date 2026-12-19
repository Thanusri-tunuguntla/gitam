from uuid import UUID
from fastapi import APIRouter, HTTPException, UploadFile, File, WebSocket, WebSocketDisconnect, status
from app.websocket.connection_manager import manager

router = APIRouter(tags=["Chat"])

ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp"}


@router.get("/api/conversations")
async def list_conversations():
    """List private and group conversations for the authenticated user."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Pending DB wiring")


@router.get("/api/conversations/{conversation_id}/messages")
async def get_messages(conversation_id: UUID, limit: int = 50, offset: int = 0):
    """Return paginated chat history after verifying conversation membership."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Pending DB wiring")


@router.post("/api/conversations/{conversation_id}/attachments")
async def upload_chat_attachment(conversation_id: UUID, file: UploadFile = File(...)):
    """Validate JPEG/PNG/WebP image and upload to private Supabase Storage bucket."""
    if file.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported image format. Allowed: JPEG, PNG, WebP.",
        )
    # TODO(Member 2): Verify conversation membership and upload via private Supabase Storage helper.
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Pending Storage wiring")


@router.websocket("/ws/chat/{conversation_id}")
async def chat_websocket(websocket: WebSocket, conversation_id: UUID):
    """Real-time private/group chat WebSocket endpoint."""
    # TODO(Member 2): Validate Supabase JWT from query/header and verify conversation_members before accept().
    await manager.connect_to_conversation(conversation_id, websocket)
    try:
        while True:
            data = await websocket.receive_json()
            # TODO(Member 4): Persist message to `messages` table and notify offline members.
            await manager.broadcast_to_conversation(
                conversation_id,
                {"type": "message.new", "data": data},
            )
    except WebSocketDisconnect:
        manager.disconnect_from_conversation(conversation_id, websocket)
