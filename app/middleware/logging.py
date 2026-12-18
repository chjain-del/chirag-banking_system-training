
import logging
import time

from fastapi import Request


logger = logging.getLogger("banking_system")


async def logging_middleware(request: Request, call_next):

    # Request start time
    start_time = time.perf_counter()

    # Process the request
    response = await call_next(request)

    # Calculate response time
    process_time = time.perf_counter() - start_time

    # Log request details
    logger.info(
        "%s %s | Status: %s | Time: %.4f seconds",
        request.method,
        request.url.path,
        response.status_code,
        process_time
    )

    return response
