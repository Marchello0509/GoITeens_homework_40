from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from src.database.db import get_db
from src.database.models import Skill, User, Exchange, ExchangeStatus

router = APIRouter(prefix="/stats", tags=["stats"])

@router.get("/top-skills")
async def top_skills(db: Session = Depends(get_db)):
    result = (
        db.query(Skill.title, func.count(Skill.users).label("popularity"))
        .join(Skill.users)
        .group_by(Skill.id)
        .order_by(desc("popularity"))
        .limit(10)
        .all()
    )
    return result

@router.get("/active-users")
async def active_users(db: Session = Depends(get_db)):
    result = (
        db.query(User.username, func.count(Exchange.id).label("activity"))
        .join(User.sent_exchanges)
        .group_by(User.id)
        .order_by(desc("activity"))
        .limit(10)
        .all()
    )
    return result

@router.get("/exchange-success-rate")
async def exchange_success_rate(db: Session = Depends(get_db)):
    total = db.query(func.count(Exchange.id)).scalar()
    completed = db.query(func.count(Exchange.id)).filter(Exchange.status == ExchangeStatus.completed).scalar()
    success_rate = (completed / total * 100) if total else 0
    return {"total_exchanges": total, "completed": completed, "success_rate": round(success_rate, 2)}