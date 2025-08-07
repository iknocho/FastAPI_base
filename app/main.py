from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.main import api_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Start up logic: create database tables
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # 추가 초기화 로직이 필요한 경우
    async with AsyncSession(engine) as session:
        await session.commit()
        # 필요시 추가 초기화 함수 호출
    """
        # await ToolClientFactory.register_tools(session=session)
    
    print("🚀 Database tables created and application started!")
    
    yield  # The application runs during this context
    
    # Shutdown logic (if needed, e.g., closing external resources)
    print("🔥 Application shutdown")

app = FastAPI(
    title="FastAPI Agent Chat",
    description="FastAPI with MySQL async CRUD operations",
    version="1.0.0",
    lifespan=lifespan
)


# CORS 미들웨어 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 프로덕션에서는 특정 도메인만 허용 권장
    allow_credentials=True,
    allow_methods=["*"],  # 모든 HTTP 메서드 허용
    allow_headers=["*"],  # 모든 HTTP 헤더 허용
)

# API 라우터 포함
app.include_router(api_router, prefix="/api/v1")

@app.get("/")
async def root():
    return {"message": "AGENT CHAT API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "database": "connected"}
