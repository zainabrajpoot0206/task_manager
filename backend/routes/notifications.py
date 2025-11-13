from fastapi import APIRouter, BackgroundTasks, Depends
from backend.models.notification import NotificationCreate, NotificationResponse
from backend.dependencies import get_db, get_current_user
from backend.utils.role_checker import verify_role

from backend.utils.email_utils import send_email
from bson import ObjectId

router = APIRouter(prefix="/notifications", tags=["Notifications"])

# ---- Send Email Notification Manually ----
@router.post("/send", response_model=NotificationResponse)
async def send_notification(
    notif: NotificationCreate,
    background_tasks: BackgroundTasks,
    current_user=Depends(get_current_user),
    db=Depends(get_db)
):
    # Only Admin can send notifications manually
    verify_role(current_user, allowed_roles=["admin"])

    # Get recipient email
    user = await db["users"].find_one({"_id": ObjectId(notif.user_id)})
    if not user:
        return {"detail": "User not found"}

    # Insert into notifications collection
    notif_dict = notif.dict()
    notif_dict["sent"] = False
    notif_dict["_id"] = ObjectId()
    await db["notifications"].insert_one(notif_dict)

    # Send email in background
    background_tasks.add_task(
        send_email,
        recipient_email=user["email"],
        subject="Notification",
        body=notif.message
    )

    return NotificationResponse(
        id=str(notif_dict["_id"]),
        task_id=notif.task_id,
        user_id=notif.user_id,
        message=notif.message,
        sent=notif_dict["sent"],
        created_at=notif_dict.get("created_at")
    )
