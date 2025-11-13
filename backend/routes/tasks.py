from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from datetime import datetime
from backend.models.task import TaskCreate, TaskUpdate, TaskResponse, TaskModel
from backend.models.notification import NotificationModel, NotificationCreate
from backend.dependencies import get_db, get_current_user
from backend.utils.role_checker import verify_role

from backend.utils.email_utils import send_email
from bson import ObjectId
from bson.errors import InvalidId

router = APIRouter(prefix="/tasks", tags=["Tasks"])

# ---- Create & Assign Task (Admin only) ----
@router.post("/", response_model=TaskResponse)
async def create_task(
    task: TaskCreate,
    background_tasks: BackgroundTasks,
    current_user=Depends(get_current_user),
    db=Depends(get_db)
):
    # Only Admin can create tasks
    verify_role(current_user, allowed_roles=["admin"])

    task_dict = task.dict()
    try:
        task_dict["assigned_to"] = ObjectId(task_dict["assigned_to"])
    except (InvalidId, TypeError):
        raise HTTPException(status_code=400, detail="Invalid assigned_to user id")
    task_dict.update({
        "assigned_by": ObjectId(current_user["id"]),
        "status": "Pending",
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    })

    result = await db["tasks"].insert_one(task_dict)
    task_dict["_id"] = result.inserted_id

    # Create Notification
    notif = NotificationCreate(
        task_id=str(task_dict["_id"]),
        user_id=task.assigned_to,
        message=f"You have a new task: {task.title}"
    )
    await db["notifications"].insert_one(notif.dict())

    # Send background email
    background_tasks.add_task(
        send_email,
        recipient_email=(await db["users"].find_one({"_id": ObjectId(task.assigned_to)}))["email"],
        subject="New Task Assigned",
        body=notif.message
    )

    return TaskResponse(
        id=str(task_dict["_id"]),
        title=task_dict["title"],
        description=task_dict["description"],
        assigned_to=str(task_dict["assigned_to"]),
        assigned_by=str(task_dict["assigned_by"]),
        status=task_dict["status"],
        priority=task_dict["priority"],
        due_date=task_dict["due_date"],
        created_at=task_dict["created_at"],
        updated_at=task_dict["updated_at"]
    )

# ---- View Tasks (Admin sees all, Employee sees own) ----
@router.get("/", response_model=list[TaskResponse])
async def view_tasks(
    current_user=Depends(get_current_user),
    db=Depends(get_db)
):
    if current_user["role"] == "admin":
        tasks_cursor = db["tasks"].find()
    else:
        try:
            user_oid = ObjectId(current_user["id"])
            tasks_cursor = db["tasks"].find({
                "$or": [
                    {"assigned_to": user_oid},
                    {"assigned_to": current_user["id"]}
                ]
            })
        except (InvalidId, TypeError):
            tasks_cursor = db["tasks"].find({"assigned_to": current_user["id"]})
    
    tasks = []
    async for t in tasks_cursor:
        tasks.append(TaskResponse(
            id=str(t["_id"]),
            title=t["title"],
            description=t["description"],
            assigned_to=str(t["assigned_to"]),
            assigned_by=str(t["assigned_by"]),
            status=t["status"],
            priority=t["priority"],
            due_date=t["due_date"],
            created_at=t["created_at"],
            updated_at=t["updated_at"]
        ))
    return tasks

# ---- Update Task (Employee only) ----
@router.put("/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: str,
    task_update: TaskUpdate,
    current_user=Depends(get_current_user),
    db=Depends(get_db)
):
    # Only assigned employee can update
    task = await db["tasks"].find_one({"_id": ObjectId(task_id)})
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if str(task["assigned_to"]) != current_user["id"]:
        raise HTTPException(status_code=403, detail="Not allowed to update this task")

    update_data = {k: v for k, v in task_update.dict().items() if v is not None}
    update_data["updated_at"] = datetime.utcnow()

    await db["tasks"].update_one({"_id": ObjectId(task_id)}, {"$set": update_data})
    task.update(update_data)

    return TaskResponse(
        id=str(task["_id"]),
        title=task["title"],
        description=task["description"],
        assigned_to=str(task["assigned_to"]),
        assigned_by=str(task["assigned_by"]),
        status=task["status"],
        priority=task["priority"],
        due_date=task["due_date"],
        created_at=task["created_at"],
        updated_at=task["updated_at"]
    )

# ---- Delete Task (Admin only) ----
@router.delete("/{task_id}")
async def delete_task(
    task_id: str,
    current_user=Depends(get_current_user),
    db=Depends(get_db)
):
    verify_role(current_user, allowed_roles=["admin"])
    result = await db["tasks"].delete_one({"_id": ObjectId(task_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Task not found")
    return {"detail": "Task deleted successfully"}
