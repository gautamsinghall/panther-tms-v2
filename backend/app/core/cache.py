import json
import logging
import time
from datetime import date, datetime
from decimal import Decimal
from typing import Any, Optional, Tuple

import redis.asyncio as aioredis

from app.core.config import settings

logger = logging.getLogger(__name__)

_redis_client: Optional[aioredis.Redis] = None
_redis_down_until: float = 0.0
_REDIS_COOLDOWN_SEC = 60.0

# In-process fallback TTL cache: key -> (json_str, expire_monotonic)
_local_cache: dict[str, Tuple[str, float]] = {}
_local_versions: dict[str, int] = {}
_MAX_LOCAL_ENTRIES = 2000


def _json_default(obj: Any) -> Any:
    if isinstance(obj, (datetime, date)):
        return obj.isoformat()
    if isinstance(obj, Decimal):
        return str(obj)
    raise TypeError(f"Object of type {type(obj).__name__} is not JSON serializable")


def _get_redis() -> Optional[aioredis.Redis]:
    global _redis_client, _redis_down_until
    now = time.monotonic()
    if now < _redis_down_until:
        return None
    if _redis_client is None:
        try:
            _redis_client = aioredis.from_url(
                settings.redis_connection_url,
                decode_responses=True,
                socket_connect_timeout=0.2,
                socket_timeout=0.2,
            )
        except Exception:
            _redis_down_until = now + _REDIS_COOLDOWN_SEC
            return None
    return _redis_client


def _mark_redis_down() -> None:
    global _redis_down_until
    _redis_down_until = time.monotonic() + _REDIS_COOLDOWN_SEC


def _prune_local_if_needed() -> None:
    if len(_local_cache) <= _MAX_LOCAL_ENTRIES:
        return
    now = time.monotonic()
    expired = [k for k, (_, exp) in _local_cache.items() if exp <= now]
    for k in expired:
        _local_cache.pop(k, None)
    if len(_local_cache) > _MAX_LOCAL_ENTRIES:
        # Evict oldest 25% insertion-order entries
        for k in list(_local_cache.keys())[: _MAX_LOCAL_ENTRIES // 4]:
            _local_cache.pop(k, None)


async def get_tenant_cache_version(scope: str) -> int:
    """Return current cache epoch for a tenant/db scope so writes invalidate in O(1)."""
    ver_key = f"panther:ver:{scope}"
    r = _get_redis()
    if r is not None:
        try:
            val = await r.get(ver_key)
            if val is not None:
                return int(val)
            return 1
        except Exception:
            _mark_redis_down()
    return _local_versions.get(scope, 1)


async def bump_tenant_cache_version(scope: str) -> None:
    """Invalidate all versioned cache entries for a tenant/db scope."""
    ver_key = f"panther:ver:{scope}"
    _local_versions[scope] = _local_versions.get(scope, 1) + 1
    r = _get_redis()
    if r is not None:
        try:
            await r.incr(ver_key)
        except Exception:
            _mark_redis_down()


async def cache_get(key: str) -> Optional[Any]:
    r = _get_redis()
    if r is not None:
        try:
            raw = await r.get(key)
            if raw is not None:
                return json.loads(raw)
        except Exception:
            _mark_redis_down()

    entry = _local_cache.get(key)
    if entry is not None:
        raw, exp = entry
        if time.monotonic() < exp:
            return json.loads(raw)
        _local_cache.pop(key, None)
    return None


async def cache_set(key: str, value: Any, ttl_seconds: int = 60) -> None:
    try:
        raw = json.dumps(value, default=_json_default)
    except Exception:
        return

    r = _get_redis()
    if r is not None:
        try:
            await r.set(key, raw, ex=ttl_seconds)
            return
        except Exception:
            _mark_redis_down()

    _prune_local_if_needed()
    _local_cache[key] = (raw, time.monotonic() + ttl_seconds)


async def cache_delete(key: str) -> None:
    _local_cache.pop(key, None)
    r = _get_redis()
    if r is not None:
        try:
            await r.delete(key)
        except Exception:
            _mark_redis_down()


async def cached_tenant_call(
    db: Any,
    cache_key: str,
    ttl_seconds: int,
    fn: Any,
    schema: Any = None,
) -> Any:
    """Versioned per-tenant cache helper; bypasses in-memory unit-test DBs."""
    scope = getattr(getattr(db.get_bind(), "url", None), "database", None) or "default"
    if scope == ":memory:":
        return await fn()
    ver = await get_tenant_cache_version(scope)
    full_key = f"panther:{scope}:v{ver}:{cache_key}"
    cached = await cache_get(full_key)
    if cached is not None:
        return cached
    res = await fn()
    try:
        if schema is not None:
            if isinstance(res, list):
                payload = [schema.model_validate(x, from_attributes=True).model_dump(mode="json") for x in res]
            else:
                payload = schema.model_validate(res, from_attributes=True).model_dump(mode="json")
        elif isinstance(res, list):
            payload = [x.model_dump(mode="json") if hasattr(x, "model_dump") else x for x in res]
        elif hasattr(res, "model_dump"):
            payload = res.model_dump(mode="json")
        else:
            payload = res
        await cache_set(full_key, payload, ttl_seconds=ttl_seconds)
    except Exception:
        pass
    return res
