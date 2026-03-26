from pydantic import BaseModel, Field, EmailStr, field_validator
from typing import Optional

# Задание 3.1
class UserCreate(BaseModel):
    name: str = Field(..., min_length=1, description="Имя пользователя")
    email: EmailStr = Field(..., description="Валидный email")
    age: Optional[int] = Field(None, ge=0, description="Возраст ≥ 0")
    is_subscribed: Optional[bool] = Field(False, description="Подписка на рассылку")

# Задание 5.5
class CommonHeaders(BaseModel):
    user_agent: str = Field(..., alias="User-Agent")
    accept_language: str = Field(..., alias="Accept-Language")

    @field_validator("accept_language")
    @classmethod
    def validate_language(cls, v: str) -> str:
        if "," not in v and ";" not in v:
            raise ValueError("Неверный формат Accept-Language")
        return v