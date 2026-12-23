import logging
import re

from core.exceptions import (
    CaptchaError,
    DatabaseError,
    EmailQuotaExceededError,
    IntegrityConstraintError,
    InvalidCodeError,
    InvalidCredentialsError,
    InvalidTokenTypeError,
    TokenValidationError,
    TooManyRequestsError,
    UserBlockedError,
)
from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from starlette.responses import JSONResponse

log = logging.getLogger(__name__)


def _translate_validation_error(error: dict) -> str:
    loc = error.get("loc") or ()
    field = str(loc[-1]) if loc else ""
    err_type = str(error.get("type", ""))
    msg = str(error.get("msg", ""))

    if msg.startswith("Value error, "):
        text = msg[len("Value error, "):].strip()
        if re.search(r"[А-Яа-яЁё]", text):
            return text
        return "Проверьте правильность введённых данных."

    if err_type == "missing" or "Field required" in msg:
        return "Заполните все обязательные поля."
    if field == "email" or "valid email" in msg.lower():
        return "Введите корректный email."
    if err_type == "string_too_short":
        return "Слишком короткое значение."
    if err_type == "string_too_long":
        return "Слишком длинное значение."
    if "valid string" in msg or "valid integer" in msg:
        return "Некорректный формат данных."
    return "Проверьте правильность введённых данных."


def register_exception_handlers(app: FastAPI):
    @app.exception_handler(RequestValidationError)
    async def validation_error(request: Request, exc: RequestValidationError):
        items = []
        seen = set()
        for error in exc.errors():
            message = _translate_validation_error(error)
            if message in seen:
                continue
            seen.add(message)
            items.append(
                {
                    "loc": list(error.get("loc", ())),
                    "msg": message,
                    "type": error.get("type", "value_error"),
                }
            )
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            content={"detail": items},
        )

    @app.exception_handler(InvalidCredentialsError)
    async def credentials_error(
        request: Request,
        exc: InvalidCredentialsError,
    ):
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED, content={"detail": str(exc)}
        )

    @app.exception_handler(TokenValidationError)
    async def token_validation_error(
        request: Request,
        exc: TokenValidationError,
    ):
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED, content={"detail": str(exc)}
        )

    @app.exception_handler(IntegrityConstraintError)
    async def integrity_error(
        request: Request,
        exc: IntegrityConstraintError,
    ):
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT, content={"detail": str(exc)}
        )

    @app.exception_handler(DatabaseError)
    async def database_error(request: Request, exc: DatabaseError):
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": str(exc)},
        )

    @app.exception_handler(UserBlockedError)
    async def user_blocked_error(
        request: Request,
        exc: UserBlockedError,
    ):
        return JSONResponse(
            status_code=status.HTTP_403_FORBIDDEN,
            content={"detail": str(exc)},
        )

    @app.exception_handler(InvalidTokenTypeError)
    async def invalid_token_type_error(
        request: Request,
        exc: InvalidTokenTypeError,
    ):
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED, content={"detail": str(exc)}
        )

    @app.exception_handler(InvalidCodeError)
    async def invalid_code_error(
        request: Request,
        exc: InvalidCodeError,
    ):
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST, content={"detail": str(exc)}
        )

    @app.exception_handler(TooManyRequestsError)
    async def too_many_requests_error(
        request: Request,
        exc: TooManyRequestsError,
    ):
        return JSONResponse(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            content={"detail": str(exc)},
        )

    @app.exception_handler(EmailQuotaExceededError)
    async def email_quota_error(
        request: Request,
        exc: EmailQuotaExceededError,
    ):
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={"detail": str(exc)},
        )

    @app.exception_handler(CaptchaError)
    async def captcha_error(
        request: Request,
        exc: CaptchaError,
    ):
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"detail": str(exc)},
        )
