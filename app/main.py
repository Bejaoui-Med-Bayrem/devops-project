"""HTTP layer: routes only."""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.observability import add_observability
from app.repository import TaskRepository
from app.service import TaskService

app = FastAPI(title="Task API")
add_observability(app)
service = TaskService(TaskRepository())


class NewTask(BaseModel):
    title: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/tasks")
def list_tasks():
    return service.list_tasks()


@app.post("/tasks", status_code=201)
def create_task(new_task: NewTask):
    try:
        return service.create_task(new_task.title)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))


@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int):
    if not service.delete_task(task_id):
        raise HTTPException(status_code=404, detail="task not found")
