from datetime import datetime
from typing import Annotated

from pydantic import ConfigDict, EmailStr, Field, StringConstraints
from sqlmodel import SQLModel


TextoNoVacio = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class UserCreate(SQLModel):
    model_config = ConfigDict(extra="forbid")

    username: Annotated[TextoNoVacio, Field(max_length=255)]
    full_name: Annotated[TextoNoVacio, Field(max_length=200)]
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserPublic(SQLModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    full_name: str
    email: EmailStr
    role: str
    disabled: bool
    created_at: datetime
