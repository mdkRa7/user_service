import uuid
from datetime import datetime

from domain.enums import Role
from pydantic import BaseModel, EmailStr, SecretStr, field_validator, model_validator


# Base schema
class UserschemaBase(BaseModel):
    email: EmailStr

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: EmailStr) -> str:
        # Email domains are case-insensitive; lowercasing the whole address
        # also prevents duplicate accounts like Test@example.com/test@example.com.
        return str(value).strip().lower()


# This is an input sсhema to check some fields
class UserSchemaAdd(UserschemaBase):
    password: SecretStr
    password_confirm: SecretStr
    turnstile_token: str | None = None

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: SecretStr) -> SecretStr:
        password = value.get_secret_value()
        if len(password) < 10:
            raise ValueError("Пароль должен содержать не менее 10 символов.")
        if len(password) > 128:
            raise ValueError("Пароль должен содержать не более 128 символов.")
        if not any(c.isupper() for c in password):
            raise ValueError("Пароль должен содержать хотя бы одну заглавную букву.")
        if not any((c.islower() for c in password)):
            raise ValueError("Пароль должен содержать хотя бы одну строчную букву.")
        if not any(c.isdigit() for c in password):
            raise ValueError("Пароль должен содержать хотя бы одну цифру.")
        return value

    @model_validator(mode="after")
    def validate_passwords_match(self) -> "UserSchemaAdd":
        if self.password.get_secret_value() != self.password_confirm.get_secret_value():
            raise ValueError("Пароли не совпадают.")
        return self


# This schema works when you give the client server answer
class UserSchemaRead(UserschemaBase):
    role: Role
    created_at: datetime
    id: uuid.UUID
    updated_at: datetime
