from fastapi import APIRouter, Depends, status, HTTPException, Query
from app.schemas.common import ProcessRequest, ProcessResponse, UserCreate, UserLogin, ExternalService
from app.services.external_client import ExternalClient
from app.core.security import get_current_user, create_access_token, get_password_hash
from app.db.session import AsyncSessionLocal, get_db
from app.models.request_log import RequestLog
from app.models.user import User
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import insert
from sqlalchemy.future import select
import structlog

logger = structlog.get_logger()



router = APIRouter()

@router.post("/process_data", response_model=ProcessResponse, status_code=200, tags=["process"])
async def process(
    data: dict,
    service: ExternalService = Query(..., description="Выберите внешний сервис"),
    user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Example endpoint — forwards data to external service selected by `external_service` key.
    """
    client = ExternalClient()

    service_map = {
        ExternalService.cats: "https://catfact.ninja/fact",
        ExternalService.cat_facts: "https://catfact.ninja/facts?limit=1&max_length=140",
        ExternalService.cat_breeds: "https://catfact.ninja/breeds?limit=1",
    }

    target = service_map.get(service)
    if not target:
        return {"ok": False, "status_code": 400, "data": None, "error": "Unknown external_service"}
    
    logger.info("Senden Request to externale servive", user=user, service=service, target=target)

    try:
        resp = await client.get(target)
        body = resp.json()
        logger.info("Response from external service", body=body)
        
        stmt = insert(RequestLog).values(
            url=target, 
            method="GET", 
            payload = data,
            response_code=resp.status_code, 
            response_body=str(body)
        )

        await db.execute(stmt)
        await db.commit()

        return {"ok": True, "status_code": resp.status_code, "data": body, "error": None}
    except Exception as e:
        logger.error("Ошибка при обработке запроса", error=str(e))

        return {"ok": False, "status_code": 500, "data": None, "error": str(e)}





@router.post("/register",status_code=200, tags=["AUTH"])
async def register(user: UserCreate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.username == user.username))
    if result.scalar():
        raise HTTPException(status_code=400, detail="Username already exists")
    new_user = User(
        username=user.username,
        password_hash=get_password_hash(user.password)
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return {"id": new_user.id, "username": new_user.username}

@router.post("/login",status_code=200, tags=["AUTH"])
async def login(user: UserLogin, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.username == user.username))
    db_user = result.scalar()
    if not db_user or db_user.password_hash != get_password_hash(user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_access_token(db_user.username)
    return {"access_token": token, "token_type": "bearer"}
