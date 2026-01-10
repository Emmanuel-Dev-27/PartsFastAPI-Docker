from datetime import datetime
from typing import Optional, List
from sqlmodel import Field, SQLModel, Relationship


class Cliente(SQLModel, table=True):
    """Información de clientes"""
    id: Optional[int] = Field(default=None, primary_key=True)
    identificacion: str = Field(unique=True, index=True, max_length=50)
    nombre: str = Field(index=True, max_length=200)
    telefono: Optional[str] = Field(default=None, max_length=50)
    email: str = Field(unique=True, index=True, max_length=100)
    direccion: Optional[str] = Field(default=None, max_length=500)
    puntos_fidelidad: int = Field(default=0, ge=0)
    fecha_registro: datetime = Field(default_factory=datetime.now)
    
    # Historial de compras (Ventas)
    ventas: List["Venta"] = Relationship(back_populates="cliente")


class ClienteCreate(SQLModel):
    identificacion: str
    nombre: str
    email: str
    telefono: Optional[str] = None
    direccion: Optional[str] = None


class ClienteRead(SQLModel):
    id: int
    identificacion: str
    nombre: str
    email: str
    telefono: Optional[str]
    direccion: Optional[str]
    puntos_fidelidad: int
    fecha_registro: datetime


class ClienteUpdate(SQLModel):
    identificacion: Optional[str] = None
    nombre: Optional[str] = None
    email: Optional[str] = None
    telefono: Optional[str] = None
    direccion: Optional[str] = None
    puntos_fidelidad: Optional[int] = None
