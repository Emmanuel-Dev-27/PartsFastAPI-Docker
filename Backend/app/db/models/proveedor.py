from datetime import datetime, date
from typing import Optional
from enum import Enum
from sqlmodel import Field, SQLModel, Relationship


# --- MÓDULO DE PROVEEDORES ---


class Proveedor(SQLModel, table=True):
    """Información de proveedores"""
    id: Optional[int] = Field(default=None, primary_key=True)
    nombre: str = Field(index=True, unique=True, max_length=200)
    razon_social: str = Field(max_length=300)
    ruc_nit: str = Field(unique=True, max_length=50, index=True)
    telefono: str = Field(max_length=50)
    email: str = Field(max_length=100)
    direccion: str = Field(max_length=500)
    contacto_principal: str = Field(max_length=200)
    activo: bool = Field(default=True, index=True)
    notas: Optional[str] = None
    fecha_registro: datetime = Field(default_factory=datetime.now)
    
    # Relaciones
    productos: list["ProductoProveedor"] = Relationship(back_populates="proveedor")
    ordenes_compra: list["OrdenCompra"] = Relationship(back_populates="proveedor")


class ProductoProveedor(SQLModel, table=True):
    """Relación muchos a muchos entre Producto y Proveedor"""
    id_producto: int = Field(foreign_key="producto.id", primary_key=True)
    id_proveedor: int = Field(foreign_key="proveedor.id", primary_key=True)
    precio_compra: float = Field(gt=0)
    tiempo_entrega_dias: int = Field(default=7, ge=0)
    es_proveedor_principal: bool = Field(default=False)
    fecha_asignacion: datetime = Field(default_factory=datetime.now)
    
    # Relaciones
    producto: Optional["Producto"] = Relationship()
    proveedor: Optional[Proveedor] = Relationship(back_populates="productos")


class EstadoOrdenCompra(str, Enum):
    PENDIENTE = "PENDIENTE"
    CONFIRMADA = "CONFIRMADA"
    RECIBIDA = "RECIBIDA"
    CANCELADA = "CANCELADA"


class OrdenCompra(SQLModel, table=True):
    """Órdenes de compra a proveedores"""
    id: Optional[int] = Field(default=None, primary_key=True)
    numero_orden: str = Field(unique=True, index=True, max_length=50)
    id_proveedor: int = Field(foreign_key="proveedor.id", index=True)
    fecha_orden: datetime = Field(default_factory=datetime.now, index=True)
    fecha_esperada_entrega: date
    fecha_recepcion: Optional[datetime] = None
    estado: EstadoOrdenCompra = Field(default=EstadoOrdenCompra.PENDIENTE, index=True)
    total: float = Field(default=0, ge=0)
    id_usuario_creador: int = Field(foreign_key="user.id")
    notas: Optional[str] = None
    
    # Relaciones
    proveedor: Optional[Proveedor] = Relationship(back_populates="ordenes_compra")
    detalles: list["DetalleOrdenCompra"] = Relationship(back_populates="orden_compra")
    usuario_creador: Optional["User"] = Relationship()


class DetalleOrdenCompra(SQLModel, table=True):
    """Items de cada orden de compra"""
    id: Optional[int] = Field(default=None, primary_key=True)
    id_orden_compra: int = Field(foreign_key="ordencompra.id", index=True)
    id_producto: int = Field(foreign_key="producto.id", index=True)
    cantidad_pedida: int = Field(gt=0)
    cantidad_recibida: int = Field(default=0, ge=0)
    precio_unitario: float = Field(gt=0)
    subtotal: float = Field(gt=0)
    
    # Relaciones
    orden_compra: Optional[OrdenCompra] = Relationship(back_populates="detalles")
    producto: Optional["Producto"] = Relationship()


# Schemas para requests/responses

class ProveedorCreate(SQLModel):
    """Schema para crear proveedor"""
    nombre: str
    razon_social: str
    ruc_nit: str
    telefono: str
    email: str
    direccion: str
    contacto_principal: str
    notas: Optional[str] = None


class ProveedorRead(SQLModel):
    """Schema para leer proveedor"""
    id: int
    nombre: str
    razon_social: str
    ruc_nit: str
    telefono: str
    email: str
    direccion: str
    contacto_principal: str
    activo: bool
    fecha_registro: datetime


class ProveedorUpdate(SQLModel):
    """Schema para actualizar proveedor"""
    nombre: Optional[str] = None
    razon_social: Optional[str] = None
    telefono: Optional[str] = None
    email: Optional[str] = None
    direccion: Optional[str] = None
    contacto_principal: Optional[str] = None
    notas: Optional[str] = None


class ProductoProveedorCreate(SQLModel):
    """Schema para asignar producto a proveedor"""
    id_producto: int
    id_proveedor: int
    precio_compra: float
    tiempo_entrega_dias: int = 7
    es_proveedor_principal: bool = False


class DetalleOrdenCreate(SQLModel):
    """Schema para detalle de orden"""
    id_producto: int
    cantidad_pedida: int
    precio_unitario: float


class OrdenCompraCreate(SQLModel):
    """Schema para crear orden de compra"""
    id_proveedor: int
    fecha_esperada_entrega: date
    detalles: list[DetalleOrdenCreate]
    notas: Optional[str] = None


class OrdenCompraRead(SQLModel):
    """Schema para leer orden de compra"""
    id: int
    numero_orden: str
    id_proveedor: int
    fecha_orden: datetime
    fecha_esperada_entrega: date
    fecha_recepcion: Optional[datetime]
    estado: EstadoOrdenCompra
    total: float
    notas: Optional[str]


class DetalleRecepcionInput(SQLModel):
    """Input para cada item en la recepción"""
    cantidad_recibida: int
    nuevo_precio_venta: Optional[float] = None


class RecepcionCreate(SQLModel):
    """Schema para registrar recepción de orden"""
    detalles_recepcion: dict[int, DetalleRecepcionInput]  # {id_detalle: datos_recepcion}
