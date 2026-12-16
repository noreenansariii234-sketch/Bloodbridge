from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    WebSocket,
    WebSocketDisconnect,
    Query
)
from sqlalchemy.orm import Session
from sqlalchemy import desc
from pydantic import BaseModel
from typing import Dict, List

from app.auth import get_db, get_current_user
from app.models import Notification
from app.security import decode_access_token


router = APIRouter(
    prefix="/notifications",
    tags=["Notifications"]
)


active_connections: Dict[int, List[WebSocket]] = {}


async def connect_websocket(user_id: int, websocket: WebSocket):
    await websocket.accept()

    if user_id not in active_connections:
        active_connections[user_id] = []

    active_connections[user_id].append(websocket)


def disconnect_websocket(user_id: int, websocket: WebSocket):
    if user_id in active_connections:
        if websocket in active_connections[user_id]:
            active_connections[user_id].remove(websocket)

        if not active_connections[user_id]:
            del active_connections[user_id]


async def send_notification(user_id: int, message: dict):
    connections = active_connections.get(user_id, [])

    for connection in connections.copy():
        try:
            await connection.send_json(message)

        except Exception:
            disconnect_websocket(user_id, connection)


@router.websocket("/ws/{user_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    user_id: int,
    token: str = Query(...)
):
    try:
        payload = decode_access_token(token)
        token_user_id = int(payload["sub"])

        if token_user_id != user_id:
            await websocket.close(code=1008)
            return

    except Exception:
        await websocket.close(code=1008)
        return

    await connect_websocket(user_id, websocket)

    try:
        while True:
            await websocket.receive_text()

    except WebSocketDisconnect:
        disconnect_websocket(user_id, websocket)


class NotificationCreate(BaseModel):
    title: str
    message: str


@router.post("/")
async def create_notification(
    notification: NotificationCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    new_notification = Notification(
        user_id=current_user.id,
        title=notification.title,
        message=notification.message,
        is_read=False
    )

    db.add(new_notification)
    db.commit()
    db.refresh(new_notification)

    notification_data = {
        "type": "new_notification",
        "id": new_notification.id,
        "user_id": new_notification.user_id,
        "title": new_notification.title,
        "message": new_notification.message,
        "is_read": new_notification.is_read,
        "created_at": (
            new_notification.created_at.isoformat()
            if new_notification.created_at else None
        )
    }

    await send_notification(
        current_user.id,
        notification_data
    )

    return {
        "message": "Notification created successfully",
        "notification": notification_data
    }


@router.get("/")
def get_notifications(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    notifications = (
        db.query(Notification)
        .filter(Notification.user_id == current_user.id)
        .order_by(desc(Notification.created_at))
        .all()
    )

    return {
        "total": len(notifications),
        "notifications": notifications
    }


@router.get("/unread")
def get_unread_notifications(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    notifications = (
        db.query(Notification)
        .filter(
            Notification.user_id == current_user.id,
            Notification.is_read == False
        )
        .order_by(desc(Notification.created_at))
        .all()
    )

    return {
        "unread_count": len(notifications),
        "notifications": notifications
    }


@router.patch("/{notification_id}/read")
def mark_notification_read(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    notification = (
        db.query(Notification)
        .filter(
            Notification.id == notification_id,
            Notification.user_id == current_user.id
        )
        .first()
    )

    if not notification:
        raise HTTPException(
            status_code=404,
            detail="Notification not found"
        )

    notification.is_read = True

    db.commit()
    db.refresh(notification)

    return {
        "message": "Notification marked as read"
    }


@router.patch("/read-all")
def mark_all_notifications_read(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    db.query(Notification).filter(
        Notification.user_id == current_user.id,
        Notification.is_read == False
    ).update(
        {"is_read": True},
        synchronize_session=False
    )

    db.commit()

    return {
        "message": "All notifications marked as read"
    }


@router.delete("/{notification_id}")
def delete_notification(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    notification = (
        db.query(Notification)
        .filter(
            Notification.id == notification_id,
            Notification.user_id == current_user.id
        )
        .first()
    )

    if not notification:
        raise HTTPException(
            status_code=404,
            detail="Notification not found"
        )

    db.delete(notification)
    db.commit()

    return {
        "message": "Notification deleted successfully"
    }