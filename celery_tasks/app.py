from core.settings import settings
from celery import Celery
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from core.db_connection import async_db_connect
from celery_tasks.model import Task, TaskStatus
from asyncio import run
from time import sleep

celery = Celery(
    "trabajadores",
    broker=settings.celery_broker,
    backend=settings.celery_result,
)

@celery.task(bind=True)
def process_task(self, task_id: int, payload: str):
    # Simulación de procesamiento pesado
    sleep(20)
    result = payload[::-1]  # Ejemplo: invertir string
    # Guardar resultado en la base de datos (asíncrono)
    run(update_task_result(task_id, result))
    return result

async def update_task_result(task_id: int, result: str):
    async with async_db_connect.session_marker() as session:
        task = await session.get(Task, task_id)
        if task:
            task.status = TaskStatus.SUCCESS
            task.result = result
            await session.commit()
