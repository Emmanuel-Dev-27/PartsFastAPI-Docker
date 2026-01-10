from typing import Optional
from enum import Enum
from sqlmodel import Field, SQLModel


class UserRole(str, Enum):
    ADMIN = "ADMIN"
    VENDEDOR = "VENDEDOR"
    ALMACENISTA = "ALMACENISTA"
    GERENTE = "GERENTE"


class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(index=True, unique=True)
    full_name: Optional[str] = None
    email: str = Field(unique=True)
    hashed_password: str
    disabled: bool = Field(default=False)
    role: UserRole = Field(default=UserRole.VENDEDOR)


class UserCreate(SQLModel):
    username: str
    email: str
    password: str
    full_name: Optional[str] = None
    role: Optional[UserRole] = UserRole.VENDEDOR


class UserRead(SQLModel):
    id: int
    username: str
    email: str
    full_name: Optional[str] = None
    role: UserRole


class UserUpdate(SQLModel):
    email: Optional[str] = None
    password: Optional[str] = None
    full_name: Optional[str] = None
    role: Optional[UserRole] = None
