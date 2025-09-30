from fastapi import APIRouter, Depends, status, HTTPException
from app.models.request_log import RequestLog
from app.db.session import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import update, delete
from typing import List, Optional

router = APIRouter()

# Получить все логи
@router.get("/request_logs", response_model=List[dict], tags=["RequestLog"])
async def get_logs(skip: int = 0, limit: int = 10, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(RequestLog).offset(skip).limit(limit))
    logs = result.scalars().all()
    return [log.__dict__ for log in logs]

# Получить лог по id
@router.get("/request_logs/{log_id}", response_model=dict, tags=["RequestLog"])
async def get_log(log_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(RequestLog).where(RequestLog.id == log_id))
    log = result.scalar()
    if not log:
        raise HTTPException(status_code=404, detail="Log not found")
    return log.__dict__

# Создать лог
@router.post("/request_logs", response_model=dict, tags=["RequestLog"])
async def create_log(log: dict, db: AsyncSession = Depends(get_db)):
    new_log = RequestLog(**log)
    db.add(new_log)
    await db.commit()
    await db.refresh(new_log)
    return new_log.__dict__

# Обновить лог
@router.put("/request_logs/{log_id}", response_model=dict, tags=["RequestLog"])
async def update_log(log_id: int, log_data: dict, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(RequestLog).where(RequestLog.id == log_id))
    log = result.scalar()
    if not log:
        raise HTTPException(status_code=404, detail="Log not found")
    for key, value in log_data.items():
        setattr(log, key, value)
    await db.commit()
    await db.refresh(log)
    return log.__dict__

# Удалить лог
@router.delete("/request_logs/{log_id}", status_code=204, tags=["RequestLog"])
async def delete_log(log_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(RequestLog).where(RequestLog.id == log_id))
    log = result.scalar()
    if not log:
        raise HTTPException(status_code=404, detail="Log not found")
    await db.delete(log)
    await db.commit()