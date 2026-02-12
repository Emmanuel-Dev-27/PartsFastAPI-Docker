from typing import Optional, List
from sqlmodel import Field, SQLModel, Relationship


# --- MÓDULO DE CATÁLOGO ---


class Marca(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    nombre: str = Field(index=True)
    productos: List["Producto"] = Relationship(back_populates="marca")


class MarcaCreate(SQLModel):
    nombre: str


class Categoria(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    nombre: str
    productos: List["Producto"] = Relationship(back_populates="categoria")


class CategoriaCreate(SQLModel):
    nombre: str


# Mantengo compatibilidad: Vehiculo y Compatibilidad en archivo propio o aquí


class Compatibilidad(SQLModel, table=True):
    id_producto: Optional[int] = Field(default=None, foreign_key="producto.id", primary_key=True)
    id_vehiculo: Optional[int] = Field(default=None, foreign_key="vehiculo.id", primary_key=True)
    notas: Optional[str] = None


class Vehiculo(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    marca: str = Field(index=True)
    modelo: str = Field(index=True)
    anio_desde: int
    anio_hasta: int
    productos_compatibles: List["Producto"] = Relationship(
        back_populates="vehiculos_compatibles", link_model=Compatibilidad
    )


class Producto(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    sku: str = Field(unique=True, index=True)
    codigo_fabricante: str
    nombre: str
    descripcion: Optional[str] = Field(default=None, max_length=1000)
    imagen_url: Optional[str] = Field(default=None, max_length=500)
    es_universal: bool = Field(default=False)
    precio_venta: float
    stock_minimo: int = Field(default=5)

    id_marca: int = Field(foreign_key="marca.id")
    id_categoria: int = Field(foreign_key="categoria.id")

    marca: Optional[Marca] = Relationship(back_populates="productos")
    categoria: Optional[Categoria] = Relationship(back_populates="productos")
    vehiculos_compatibles: List[Vehiculo] = Relationship(
        back_populates="productos_compatibles", link_model=Compatibilidad
    )
    
    # Relación con inventario
    inventario: Optional["Inventario"] = Relationship(back_populates="producto")

    @property
    def stock_actual(self) -> int:
        return self.inventario.cantidad_actual if self.inventario else 0


class ProductoCreate(SQLModel):
    sku: str
    codigo_fabricante: str
    nombre: str
    descripcion: Optional[str] = None
    imagen_url: Optional[str] = None
    es_universal: bool = False
    precio_venta: float
    stock_minimo: int = 5
    id_marca: int
    id_categoria: int


class ProductoUpdate(SQLModel):
    sku: Optional[str] = None
    codigo_fabricante: Optional[str] = None
    nombre: Optional[str] = None
    descripcion: Optional[str] = None
    imagen_url: Optional[str] = None
    es_universal: Optional[bool] = None
    precio_venta: Optional[float] = None
    stock_minimo: Optional[int] = None
    id_marca: Optional[int] = None
    id_categoria: Optional[int] = None


class ProductoRead(SQLModel):
    id: int
    sku: str
    nombre: str
    descripcion: Optional[str] = None
    imagen_url: Optional[str] = None
    precio_venta: float
