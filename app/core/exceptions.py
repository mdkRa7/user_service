# Custom exceptions to catch them automatically
# and isolate the core layer because it is the lowest layer


class InvalidTokenTypeError(Exception):
    # its the best thing i have ever made for the last time
    def __init__(self, message: str = "Неверный тип токена. Войдите снова."):
        super().__init__(message)


class TokenValidationError(Exception):
    def __init__(self, message: str = "Сессия истекла. Войдите снова."):
        super().__init__(message)


class IntegrityConstraintError(Exception):
    def __init__(self, message: str = "Аккаунт с таким email уже существует."):
        super().__init__(message)


class DatabaseError(Exception):
    def __init__(self, message: str = "Сервис временно недоступен. Попробуйте позже."):
        super().__init__(message)


class InvalidCredentialsError(Exception):
    def __init__(self, message: str = "Неверный email или пароль."):
        super().__init__(message)


class UserBlockedError(Exception):
    def __init__(self, message: str = "Аккаунт заблокирован. Обратитесь к администратору."):
        super().__init__(message)


class InvalidCodeError(Exception):
    def __init__(self, message: str = "Неверный или устаревший код подтверждения."):
        super().__init__(message)


class TooManyRequestsError(Exception):
    def __init__(self, message: str = "Слишком много попыток. Попробуйте позже."):
        super().__init__(message)


class EmailQuotaExceededError(Exception):
    def __init__(self, message: str = "Лимит отправки писем на сегодня исчерпан. Попробуйте завтра."):
        super().__init__(message)


class CaptchaError(Exception):
    def __init__(self, message: str = "Не удалось пройти проверку безопасности. Попробуйте ещё раз."):
        super().__init__(message)
