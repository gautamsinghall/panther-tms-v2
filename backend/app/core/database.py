from collections import OrderedDict
from typing import Dict
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from app.core.config import settings


def _pg_connect_args(url: str) -> dict:
    if url.startswith("postgresql"):
        return {
            "command_timeout": 30,
            "server_settings": {
                "statement_timeout": "30000",
                "lock_timeout": "10000",
            },
        }
    return {}


# Control plane DB engine & session maker
# Pool sizing: 2 workers × pool_size=5 = 10 connections reserved for control plane
control_engine: AsyncEngine = create_async_engine(
    settings.control_db_async_url,
    echo=False,
    pool_size=5,
    max_overflow=5,
    pool_timeout=10,
    pool_recycle=1800,
    pool_pre_ping=True,
    connect_args=_pg_connect_args(settings.control_db_async_url),
)

ControlSessionLocal = async_sessionmaker(
    bind=control_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)

async def get_control_db():
    async with ControlSessionLocal() as session:
        yield session


# Registry of tenant DB engines: db_name -> AsyncEngine (LRU bounded to cap total PG connections)
_MAX_TENANT_ENGINES = 32
_tenant_engines: "OrderedDict[str, AsyncEngine]" = OrderedDict()
_tenant_session_makers: Dict[str, async_sessionmaker] = {}

def get_tenant_engine(db_name: str) -> AsyncEngine:
    if db_name in _tenant_engines:
        _tenant_engines.move_to_end(db_name)
        return _tenant_engines[db_name]
    if len(_tenant_engines) >= _MAX_TENANT_ENGINES:
        evict_db, _ = _tenant_engines.popitem(last=False)
        _tenant_session_makers.pop(evict_db, None)
    url = settings.get_tenant_db_async_url(db_name)
    _tenant_engines[db_name] = create_async_engine(
        url,
        echo=False,
        pool_size=8,
        max_overflow=8,
        pool_timeout=15,
        pool_recycle=1800,
        pool_pre_ping=True,
        connect_args=_pg_connect_args(url),
    )
    return _tenant_engines[db_name]

def get_tenant_session_maker(db_name: str) -> async_sessionmaker:
    if db_name not in _tenant_session_makers:
        engine = get_tenant_engine(db_name)
        _tenant_session_makers[db_name] = async_sessionmaker(
            bind=engine,
            class_=AsyncSession,
            expire_on_commit=False,
            autocommit=False,
            autoflush=False,
        )
    return _tenant_session_makers[db_name]

async def close_all_connections():
    await control_engine.dispose()
    for engine in _tenant_engines.values():
        await engine.dispose()
    _tenant_engines.clear()
    _tenant_session_makers.clear()
