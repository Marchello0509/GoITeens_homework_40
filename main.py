from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import uvicorn

from src.database.db import engine, get_db
from src.database.models import Base
from src.routes import users, skills, exchanges, reviews

Base.metadata.create_all(bind=engine)

@asynccontextmanager
async def lifespan(app: FastAPI):
    print('🚀 SkillSwap API запущено!')
    print('📚 Документация доступна на: http://localhost:8000/docs')
    yield
    print('🛑 SkillSwap API остановлен')

app = FastAPI(
    title='SkillSwap API',
    description='REST API для платформы обмена навыками',
    version='2.0.0',
    docs_url='/docs',
    redoc_url='/redoc',
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=['http://localhost:3000'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*']
)

app.include_router(users.router, prefix='/api')
app.include_router(skills.router, prefix='/api')
app.include_router(exchanges.router, prefix='/api')
app.include_router(reviews.router, prefix='/api')

if __name__ == "__main__":
    uvicorn.run(f"{__name__}:app", port=8000, reload=True)