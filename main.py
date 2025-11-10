from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from celery_tasks.model import Task, TaskStatus
from core.db_connection import async_db_connect, Base
from celery_tasks.schema import TaskCreate, TaskResponse
from celery_tasks.app import celery, process_task


app = FastAPI(title="Async Azure Example")

@app.on_event("startup")
async def startup():
    async with async_db_connect.engine_data.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

@app.post("/tasks/", response_model=TaskResponse)
async def create_task(task: TaskCreate, db: AsyncSession = Depends(async_db_connect.get_async_db_data)):
    new_task = Task(status=TaskStatus.PENDING)
    db.add(new_task)
    await db.commit()
    await db.refresh(new_task)
    celery_id = process_task.delay(new_task.id, task.payload).id
    new_task.celery_id = celery_id
    await db.commit()
    await db.refresh(new_task)
    return TaskResponse(
        id=new_task.id,
        celery_id=new_task.celery_id,
        status=new_task.status,
        result=new_task.result,
        created_at=str(new_task.created_at),
        updated_at=str(new_task.updated_at),
    )

@app.get("/tasks/{task_id}", response_model=TaskResponse)
async def get_task(task_id: int, db: AsyncSession = Depends(async_db_connect.get_async_db_data)):
    task = await db.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return TaskResponse(
        id=task.id,
        celery_id=task.celery_id,
        status=task.status,
        result=task.result,
        created_at=str(task.created_at),
        updated_at=str(task.updated_at),
    )

@app.get("/health")
async def health():
    return {"status": "ok"}
