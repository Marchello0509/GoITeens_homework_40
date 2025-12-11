from typing import List, Optional
from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.orm import Session
from datetime import datetime

from src.database.db import get_db
from src.schemas import ExchangeCreate, ExchangeUpdate, ExchangeResponse, ExchangeStatus
from src.repository import exchanges as repository_exchanges

router = APIRouter(prefix='/exchanges', tags=['exchanges'])


@router.get('/', response_model=List[ExchangeResponse])
async def read_exchanges(
    skip: int = 0,
    limit: int = 100,
    status_filter: Optional[ExchangeStatus] = None,
    user_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    exchanges = await repository_exchanges.get_exchanges(
        db, skip, limit, status_filter, user_id
    )
    return exchanges


@router.get('/{exchange_id}', response_model=ExchangeResponse)
async def read_exchange(exchange_id: int, db: Session = Depends(get_db)):
    exchange = await repository_exchanges.get_exchange(db, exchange_id)
    if exchange is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f'Обмен с ID {exchange_id} не найден'
        )
    return exchange


@router.post('/', response_model=ExchangeResponse, status_code=status.HTTP_201_CREATED)
async def create_exchange(
    exchange: ExchangeCreate,
    sender_id: int = 1,
    db: Session = Depends(get_db)
):
    if sender_id == exchange.receiver_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Нельзя создать обмен с самим собой'
        )
    return await repository_exchanges.create_exchange(db, exchange, sender_id)


@router.put('/{exchange_id}', response_model=ExchangeResponse)
async def update_exchange_status(
    exchange_id: int,
    exchange_update: ExchangeUpdate,
    current_user_id: int = 1,
    db: Session = Depends(get_db)
):
    exchange = await repository_exchanges.update_exchange(
        db, exchange_id, exchange_update, current_user_id
    )
    if exchange is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f'Обмен с ID {exchange_id} не найден'
        )
    return exchange


@router.get('/my/sent', response_model=List[ExchangeResponse])
async def read_my_sent_exchanges(
    user_id: int = 1,
    db: Session = Depends(get_db)
):
    return await repository_exchanges.get_user_sent_exchanges(db, user_id)


@router.get('/my/received', response_model=List[ExchangeResponse])
async def read_my_received_exchanges(
    user_id: int = 1,
    db: Session = Depends(get_db)
):
    return await repository_exchanges.get_user_received_exchanges(db, user_id)

@router.get('/filter', response_model=List[ExchangeResponse])
async def filter_exchanges(
    user_id: Optional[int] = None,
    status: Optional[ExchangeStatus] = None,
    from_date: Optional[datetime] = None,
    to_date: Optional[datetime] = None,
    sort: str = "desc",
    db: Session = Depends(get_db)
):
    return await repository_exchanges.get_filtered_exchanges(
        db, user_id, status, from_date, to_date, sort
    )