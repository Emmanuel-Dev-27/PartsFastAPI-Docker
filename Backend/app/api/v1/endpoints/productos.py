from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlmodel import Session

from app.db.session import get_session
from app.crud import crud_producto
from app.db.models.catalogo import Producto, ProductoUpdate

router = APIRouter(prefix="/productos", tags=["productos"])


@router.get("/")
async def listar_productos(
    q: Optional[str] = Query(None, description="Búsqueda por nombre, SKU, marca o código"),
    id_vehiculo: Optional[int] = Query(None, description="Filtrar por vehículo compatible"),
    id_marca: Optional[int] = Query(None, description="Filtrar por marca"),
    id_categoria: Optional[int] = Query(None, description="Filtrar por categoría"),
    ordenar_por: str = Query("nombre", enum=["nombre", "precio", "stock"]),
    sentido: str = Query("asc", enum=["asc", "desc"]),
    offset: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    session: Session = Depends(get_session)
):
    """
    Lista productos con búsqueda avanzada, filtros, ordenamiento y paginación.
    """
    return crud_producto.get_productos_paginados(
        session, q, id_vehiculo, id_marca, id_categoria, ordenar_por, sentido, offset, limit
    )


@router.get("/marcas")
async def obtener_marcas(session: Session = Depends(get_session)):
    """Lista todas las marcas disponibles"""
    return crud_producto.get_marcas(session)


@router.get("/categorias")
async def obtener_categorias(session: Session = Depends(get_session)):
    """Lista todas las categorías disponibles"""
    return crud_producto.get_categorias(session)


@router.put("/{id}", response_model=Producto)
async def actualizar_producto(
    id: int,
    producto_in: ProductoUpdate,
    session: Session = Depends(get_session)
):
    """Actualiza un producto existente"""
    producto = crud_producto.get_producto(session=session, producto_id=id)
    if not producto:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    
    producto_actualizado = crud_producto.update_producto(
        session=session, db_producto=producto, producto_in=producto_in
    )
    return producto_actualizado

