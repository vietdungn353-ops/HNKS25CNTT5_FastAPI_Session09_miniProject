from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from datetime import datetime

app = FastAPI()

tasks_db = [
    {
        "id": 1,
        "title": "Thiet ke database Shop AI",
        "description": "Xay dung bang va toi uu index",
        "assignee": "QuyDev",
        "priority": 1,
        "status": "todo",
        "created_at": "2026-07-01T09:00:00Z"
    },
    {
        "id": 2,
        "title": "Code bo API Authen",
        "description": "Trien khai filter verify JWT token",
        "assignee": "FixerQ",
        "priority": 2,
        "status": "done",
        "created_at": "2026-07-01T10:00:00Z"
    }
]


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=100)
    description: str = Field(..., min_length=1)
    assignee: str = Field(..., min_length=1)
    priority: int = Field(..., ge=1, le=5)


class TaskUpdateStatus(BaseModel):
    status: str


@app.get("/tasks")
def get_tasks(status: str | None = None):
    result = tasks_db
    if status:
        result = [t for t in result if t["status"] == status]
    return result


@app.post("/tasks")
def create_task(task: TaskCreate):
    for t in tasks_db:
        if t["title"] == task.title:
            raise HTTPException(status_code=409, detail="Tiêu đề đã tồn tại")

    new_task = {
        "id": len(tasks_db) + 1,
        "title": task.title,
        "description": task.description,
        "assignee": task.assignee.strip(),
        "priority": task.priority,
        "status": "todo",
        "created_at": datetime.utcnow().isoformat() + "Z"
    }

    tasks_db.append(new_task)
    return new_task


@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    search_task = None

    for t in tasks_db:
        if t["id"] == task_id:
            search_task = t
            break

    if search_task is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy task")

    return search_task


@app.put("/tasks/{task_id}")
def update_task(task_id: int, body: TaskUpdateStatus):
    search_task = None

    for t in tasks_db:
        if t["id"] == task_id:
            search_task = t
            break

    if search_task is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy task")

    if search_task["status"] == "done":
        raise HTTPException(status_code=400, detail="Task đã hoàn thành")

    if body.status not in ["todo", "in_progress", "done"]:
        raise HTTPException(status_code=422, detail="Status không hợp lệ")

    search_task["status"] = body.status
    return search_task


@app.get("/tasks/analytics/dashboard")
def dashboard():
    total = len(tasks_db)
    done = 0

    for t in tasks_db:
        if t["status"] == "done":
            done += 1

    rate = 0 if total == 0 else done / total * 100

    return {
        "total_tasks": total,
        "completed_tasks": done,
        "completion_rate_percentage": round(rate, 2)
    }
