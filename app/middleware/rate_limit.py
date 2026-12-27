
from app.utils.logger import get_logger

from fastapi import Request
from fastapi.responses import JSONResponse

from app.database.redis import redis_client

logger = get_logger(__name__)

RATE_LIMIT = 5
WINDOW_SECONDS = 60

RATE_LIMIT_SCRIPT = """
local count = redis.call('INCR', KEYS[1])

if count == 1 then
    redis.call('EXPIRE', KEYS[1], ARGV[1])
end

local ttl = redis.call('TTL', KEYS[1])

return {count, ttl}
"""


async def rate_limit_middleware(request: Request, call_next):

    # Apply rate limiting only to API routes
    if not request.url.path.startswith("/api/v1/"):
        return await call_next(request)

    client_ip = request.client.host if request.client else "unknown"

    key = f"rate_limit:{client_ip}"

    try:
        result = redis_client.eval(
            RATE_LIMIT_SCRIPT,
            1,
            key,
            WINDOW_SECONDS
        )

        request_count = int(result[0])
        remaining_time = max(int(result[1]), 1)

    except Exception:
        logger.exception("Redis rate limiter failed")

        return JSONResponse(
            status_code=503,
            content={"detail": "Rate limiting service unavailable"}
        )

    if request_count > RATE_LIMIT:
        logger.warning(
            "Rate limit exceeded for IP: %s",
            client_ip
        )

        return JSONResponse(
            status_code=429,
            content={
                "detail": "Too many requests. Please try again later."
            },
            headers={"Retry-After": str(remaining_time)}
        )

    response = await call_next(request)

    response.headers["X-RateLimit-Limit"] = str(RATE_LIMIT)
    response.headers["X-RateLimit-Remaining"] = str(
        max(RATE_LIMIT - request_count, 0)
    )

    return response
