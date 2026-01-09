from datetime import datetime
from typing import Optional
from enum import Enum
from sqlmodel import Field, SQLModel, Relationship


# --- MÓDULO DE INVENTARIO ---


class TipoMovimiento(str, Enum):
    ENTRADA = "ENTRADA"
    SALIDA = "SALIDA"
    AJUSTE = "AJUSTE"
    DEVOLUCION = "DEVOLUCION"


class Inventario(SQLModel, table=True):
    """Stock actual por producto"""
    id: Optional[int] = Field(default=None, primary_key=True)
    id_producto: int = Field(foreign_key="producto.id", unique=True, index=True)
    cantidad_actual: int = Field(default=0, ge=0)
    ubicacion: Optional[str] = Field(default=None, max_length=100)
    ultima_actualizacion: datetime = Field(default_factory=datetime.now)
    
    # Relación con producto
    producto: Optional["Producto"] = Relationship(back_populates="inventario")
    
    # Relación con movimientos
    movimientos: list["MovimientoInventario"] = Relationship(back_populates="inventario")


class MovimientoInventario(SQLModel, table=True):
    """Historial de todos los cambios en el inventario"""
    id: Optional[int] = Field(default=None, primary_key=True)
    id_producto: int = Field(foreign_key="producto.id", index=True)
    id_inventario: int = Field(foreign_key="inventario.id", index=True)
    tipo_movimiento: TipoMovimiento
    cantidad: int  # Positivo para entrada, negativo para salida
    cantidad_anterior: int = Field(ge=0)
    cantidad_nueva: int = Field(ge=0)
    motivo: str = Field(max_length=500)
    referencia: Optional[str] = Field(default=None, max_length=100)  # Ej: "VENTA-001", "OC-123"
    id_usuario: Optional[int] = Field(default=None, foreign_key="user.id")
    fecha_movimiento: datetime = Field(default_factory=datetime.now, index=True)
    
    # Relaciones
    inventario: Optional[Inventario] = Relationship(back_populates="movimientos")
    usuario: Optional["User"] = Relationship()


class EstadoAlerta(str, Enum):
    ACTIVA = "ACTIVA"
    RESUELTA = "RESUELTA"
    IGNORADA = "IGNORADA"


class AlertaStock(SQLModel, table=True):
    """Alertas automáticas de stock bajo"""
    id: Optional[int] = Field(default=None, primary_key=True)
    id_producto: int = Field(foreign_key="producto.id", index=True)
    cantidad_actual: int
    stock_minimo: int
    estado: EstadoAlerta = Field(default=EstadoAlerta.ACTIVA)
    fecha_creacion: datetime = Field(default_factory=datetime.now, index=True)
    fecha_resolucion: Optional[datetime] = None
    id_usuario_resolucion: Optional[int] = Field(default=None, foreign_key="user.id")
    notas: Optional[str] = None
    
    # Relación con producto
    producto: Optional["Producto"] = Relationship()


# Schemas para requests/responses

class InventarioRead(SQLModel):
    """Schema para leer inventario"""
    id: int
    id_producto: int
    cantidad_actual: int
    ubicacion: Optional[str]
    ultima_actualizacion: datetime


class MovimientoCreate(SQLModel):
    """Schema para crear un movimiento"""
    id_producto: int
    tipo_movimiento: TipoMovimiento
    cantidad: int
    motivo: str
    referencia: Optional[str] = None


class MovimientoRead(SQLModel):
    """Schema para leer movimiento"""
    id: int
    id_producto: int
    tipo_movimiento: TipoMovimiento
    cantidad: int
    cantidad_anterior: int
    cantidad_nueva: int
    motivo: str
    referencia: Optional[str]
    fecha_movimiento: datetime


class AlertaStockRead(SQLModel):
    """Schema para leer alertas"""
    id: int
    id_producto: int
    cantidad_actual: int
    stock_minimo: int
    estado: EstadoAlerta
    fecha_creacion: datetime
