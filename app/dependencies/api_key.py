from fastapi import Header, HTTPException, status

from app.core.config import settings


def verify_api_key(
    x_api_key: str = Header(...)
):
    if x_api_key != settings.API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API Key"
        )

    return True

class APIKeyChecker:

    def __init__(self, api_key: str):
        self.api_key = api_key

    def __call__(
        self,
        x_api_key: str = Header(...)
    ):
        if x_api_key != self.api_key:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid API Key"
            )

        return True