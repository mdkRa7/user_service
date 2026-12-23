import uuid

from core import jwt_creator, limiter, settings
from domain.enums import Role
from fastapi import FastAPI, Request, Response, status
from fastapi.responses import JSONResponse
from slowapi.errors import RateLimitExceeded


async def rate_limit_exceeded_handler(
    _request: Request, _exc: RateLimitExceeded
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
        content={
            "detail": "Слишком много попыток. Подождите несколько минут и попробуйте снова."
        },
        headers={"Retry-After": "60"},
    )


def register_limiter_handler(app: FastAPI) -> None:
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, rate_limit_exceeded_handler)


def delete_cookies(response: Response) -> None:
    for key in ("access_token", "refresh_token"):
        response.delete_cookie(
            key=key,
            path="/",
            domain=settings.cookie.domain,
            secure=settings.cookie.secure,
            httponly=True,
            samesite=settings.cookie.samesite,
        )


def set_cookies(response: Response, user_id: uuid.UUID, role: Role) -> None:
    response.set_cookie(
        key="access_token",
        value=jwt_creator.create_access_token(user_id, role),
        httponly=True,
        secure=settings.cookie.secure,
        samesite=settings.cookie.samesite,
        domain=settings.cookie.domain,
        path="/",
        max_age=settings.jwt.access_exp * 60,
    )

    response.set_cookie(
        key="refresh_token",
        value=jwt_creator.create_refresh_token(user_id, role),
        httponly=True,
        secure=settings.cookie.secure,
        samesite=settings.cookie.samesite,
        domain=settings.cookie.domain,
        path="/",
        max_age=settings.jwt.refresh_exp * 24 * 60 * 60,
    )
