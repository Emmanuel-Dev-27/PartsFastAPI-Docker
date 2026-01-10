from typing import Optional, List
from sqlmodel import Session, select, or_, func, desc, asc
from app.db.models.catalogo import (
    Producto, Marca, Categoria, Vehiculo, Compatibilidad, 
    ProductoUpdate, ProductoCreate, MarcaCreate, CategoriaCreate
)
from app.db.models.inventario import Inventario


def get_productos_paginados(
    session: Session,
    q: Optional[str] = None,
    id_vehiculo: Optional[int] = None,
    id_marca: Optional[int] = None,
    id_categoria: Optional[int] = None,
    ordenar_por: str = "nombre",
    sentido: str = "asc",
    offset: int = 0,
    limit: int = 20
):
    """
    Busca y filtra productos con paginación y ordenamiento.
    """
    statement = select(Producto)

    # 1. Filtros por Categoría y Marca
    if id_marca:
        statement = statement.where(Producto.id_marca == id_marca)
    if id_categoria:
        statement = statement.where(Producto.id_categoria == id_categoria)

    # 2. Filtro de Compatibilidad por Vehículo
    if id_vehiculo:
        statement = (
            statement.join(Compatibilidad, Compatibilidad.id_producto == Producto.id)
            .where(Compatibilidad.id_vehiculo == id_vehiculo)
        )

    # 3. Búsqueda Multicampo (Nombre, SKU, Código Fabricante, Marca)
    if q:
        search_filter = or_(
            Producto.nombre.ilike(f"%{q}%"),
            Producto.sku.ilike(f"%{q}%"),
            Producto.codigo_fabricante.ilike(f"%{q}%")
        )
        
        # También buscamos por nombre de marca si es necesario
        statement = statement.join(Marca, Marca.id == Producto.id_marca)
        search_filter = or_(search_filter, Marca.nombre.ilike(f"%{q}%"))
        
        statement = statement.where(search_filter)

    # 4. Ordenamiento
    # Manejamos ordenamiento por Stock (requiere join con Inventario)
    if ordenar_por == "stock":
        statement = statement.join(Inventario, Inventario.id_producto == Producto.id, isouter=True)
        order_col = Inventario.cantidad_actual
    elif ordenar_por == "precio":
        order_col = Producto.precio_venta
    else:
        order_col = Producto.nombre

    if sentido == "desc":
        statement = statement.order_by(desc(order_col))
    else:
        statement = statement.order_by(asc(order_col))

    # 5. Paginación y Ejecución
    # Obtenemos total antes de paginar
    total = session.exec(select(func.count()).select_from(statement.subquery())).one()
    
    statement = statement.offset(offset).limit(limit)
    results = session.exec(statement).all()

    return {
        "items": [
            {
                **p.model_dump(),
                "marca": p.marca,
                "categoria": p.categoria,
                "stock_actual": p.stock_actual
            } for p in results
        ],
        "total": total,
        "offset": offset,
        "limit": limit
    }


def get_marcas(session: Session):
    return session.exec(select(Marca)).all()


def get_categorias(session: Session):
    return session.exec(select(Categoria)).all()


def get_producto(session: Session, producto_id: int) -> Optional[Producto]:
    return session.get(Producto, producto_id)


def update_producto(session: Session, db_producto: Producto, producto_in: ProductoUpdate) -> Producto:
    producto_data = producto_in.model_dump(exclude_unset=True)
    for key, value in producto_data.items():
        setattr(db_producto, key, value)
    session.add(db_producto)
    session.commit()
    session.refresh(db_producto)
    return db_producto


def create_producto(session: Session, producto_in: ProductoCreate) -> Producto:
    db_producto = Producto(**producto_in.model_dump())
    session.add(db_producto)
    session.commit()
    session.refresh(db_producto)
    
    # Inicializar inventario en 0
    from app.db.models.inventario import Inventario
    db_inventario = Inventario(id_producto=db_producto.id, cantidad_actual=0)
    session.add(db_inventario)
    session.commit()
    
    return db_producto


def create_marca(session: Session, marca_in: MarcaCreate) -> Marca:
    db_marca = Marca(**marca_in.model_dump())
    session.add(db_marca)
    session.commit()
    session.refresh(db_marca)
    return db_marca


def create_categoria(session: Session, categoria_in: CategoriaCreate) -> Categoria:
    db_categoria = Categoria(**categoria_in.model_dump())
    session.add(db_categoria)
    session.commit()
    session.refresh(db_categoria)
    return db_categoria
