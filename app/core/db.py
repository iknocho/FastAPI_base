from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
import os
import ssl
from typing import Dict, Any, AsyncGenerator, Annotated
from app.core.config import settings
from contextlib import asynccontextmanager
from fastapi import Depends

def create_ssl_context() -> ssl.SSLContext:
    """SSL context 생성"""
    # SSL 인증서 파일 경로 설정
    ssl_ca_path = os.path.join(os.getcwd(), "app/certs", "DigiCertGlobalRootCA.crt.pem")
    print(f"ssl_ca_path: {ssl_ca_path}")
    # SSL 인증서 파일 존재 여부 확인
    if not os.path.exists(ssl_ca_path):
        raise FileNotFoundError(f"SSL CA certificate file not found: {ssl_ca_path}")
    
    # SSL context 생성
    ssl_context = ssl.create_default_context()
    ssl_context.check_hostname = True
    ssl_context.verify_mode = ssl.CERT_REQUIRED
    
    # CA 인증서 로드
    ssl_context.load_verify_locations(cafile=ssl_ca_path)
    
    print(f"SSL context created with CA bundle: {ssl_ca_path}")
    return ssl_context


def get_engine_args() -> Dict[str, Any]:
    """데이터베이스 엔진 생성을 위한 인자들을 반환"""
    
    # SSL context 생성
    ssl_context = create_ssl_context()
    
    engine_args = {
        "echo": settings.debug,
        "pool_pre_ping": True,
        "pool_recycle": 300,
        "pool_size": 10,           # 기본 연결 수
        "max_overflow": 20,        # 추가 가능한 연결 수
        "pool_timeout": 30,        # 연결 대기 시간
        "connect_args": {
            # SSL context 전달
            "ssl": ssl_context,
            # 추가 aiomysql 옵션들
            "autocommit": False,
        }
    }
    
    print("SSL connection configured with custom SSL context")
    return engine_args


DATABASE_URL = settings.database_url

async_engine = create_async_engine(DATABASE_URL, **get_engine_args())

AsyncSessionLocal = async_sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False
)

async def check_pool_status():
    pool = async_engine.pool
    print(f"Pool size: {pool.size()}")
    print(f"Checked in: {pool.checkedin()}")
    print(f"Checked out: {pool.checkedout()}")
    print(f"Overflow: {pool.overflow()}")

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception as e:
            await session.rollback()
            raise e
        finally:
            await session.close()

DbSession = Annotated[AsyncSession, Depends(get_db)]

@asynccontextmanager
async def contextmanager_get_db() -> AsyncGenerator[AsyncSession, None]:
    async_session = AsyncSessionLocal()
    try:
        yield async_session
        await async_session.commit()
    except:
        await async_session.rollback()
        raise
    finally:
        await async_session.close()

