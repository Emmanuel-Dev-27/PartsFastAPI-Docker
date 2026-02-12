from datetime import datetime
from typing import Optional, List
from sqlmodel import Field, SQLModel, Relationship


class Venta(SQLModel, table=True):
    """Registro de ventas"""
    id: Optional[int] = Field(default=None, primary_key=True)
    fecha: datetime = Field(default_factory=datetime.now, index=True)
    total: float = Field(default=0.0)
    
    # Relación con Cliente
    id_cliente: Optional[int] = Field(default=None, foreign_key="cliente.id")
    cliente: Optional["Cliente"] = Relationship(back_populates="ventas")
    
    # Relación con Usuario (Vendedor)
    id_usuario: int = Field(foreign_key="user.id")
    vendedor: "User" = Relationship()
    
    # Detalles de venta
    detalles: List["DetalleVenta"] = Relationship(back_populates="venta")


class DetalleVenta(SQLModel, table=True):
    """Items de cada venta"""
    id: Optional[int] = Field(default=None, primary_key=True)
    id_venta: int = Field(foreign_key="venta.id")
    id_producto: int = Field(foreign_key="producto.id")
    cantidad: int = Field(gt=0)
    precio_unitario: float = Field(gt=0)
    subtotal: float
    
    venta: Venta = Relationship(back_populates="detalles")
    producto: "Producto" = Relationship()


class VentaCreate(SQLModel):
    id_cliente: Optional[int] = None
    detalles: List["DetalleVentaCreate"]


class DetalleVentaCreate(SQLModel):
    id_producto: int
    cantidad: int


class VentaRead(SQLModel):
    id: int
    fecha: datetime
    total: float
    id_cliente: Optional[int]
    id_usuario: int

class DetalleVentaRead(SQLModel):
    id: int
    cantidad: int
    precio_unitario: float
    subtotal: float
    producto: Optional["ProductoRead"] = None

class VentaReadWithDetails(VentaRead):
    detalles: List[DetalleVentaRead] = []

# Needed for circular imports if using ProductoRead inside DetalleVentaRead
from app.db.models.catalogo import ProductoRead
DetalleVentaRead.update_forward_refs()
VentaReadWithDetails.update_forward_refs()
