from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session

from app.db.session import get_session
from app.db.models.proveedor import (
    OrdenCompraCreate,
    OrdenCompraRead,
    EstadoOrdenCompra,
    RecepcionCreate,
)
from app.crud import crud_orden_compra
from app.auth.security import get_current_user, RoleChecker
from app.db.models.auth import User, UserRole

router = APIRouter(prefix="/ordenes-compra", tags=["ordenes-compra"])


@router.post("", response_model=OrdenCompraRead)
async def crear_orden_compra(
    orden: OrdenCompraCreate,
    session: Session = Depends(get_session),
    current_user: User = Depends(RoleChecker([UserRole.ADMIN, UserRole.GERENTE]))
):
    """Crea una nueva orden de compra (requiere permisos de gerencia)"""
    return crud_orden_compra.create_orden_compra(session, orden, current_user.id)


@router.get("", response_model=list[OrdenCompraRead])
async def listar_ordenes_compra(
    id_proveedor: Optional[int] = None,
    estado: Optional[EstadoOrdenCompra] = None,
    skip: int = 0,
    limit: int = 100,
    session: Session = Depends(get_session),
    current_user: User = Depends(RoleChecker([UserRole.ADMIN, UserRole.GERENTE, UserRole.ALMACENISTA]))
):
    """Lista órdenes de compra con filtros (requiere inicio de sesión)"""
    return crud_orden_compra.get_ordenes_compra(
        session,
        id_proveedor=id_proveedor,
        estado=estado,
        skip=skip,
        limit=limit
    )


@router.get("/{id_orden}", response_model=OrdenCompraRead)
async def obtener_orden_compra(
    id_orden: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """Obtiene una orden de compra por ID"""
    return crud_orden_compra.get_orden_compra(session, id_orden)


@router.get("/{id_orden}/detalles")
async def obtener_detalles_orden(
    id_orden: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """Obtiene los detalles de una orden con información de productos"""
    return crud_orden_compra.get_detalles_orden(session, id_orden)


@router.put("/{id_orden}/estado", response_model=OrdenCompraRead)
async def cambiar_estado_orden(
    id_orden: int,
    nuevo_estado: EstadoOrdenCompra,
    session: Session = Depends(get_session),
    current_user: User = Depends(RoleChecker([UserRole.ADMIN, UserRole.GERENTE]))
):
    """Cambia el estado de una orden de compra (requiere permisos de gerencia)"""
    return crud_orden_compra.update_estado_orden(session, id_orden, nuevo_estado)


@router.post("/{id_orden}/recepcion", response_model=OrdenCompraRead)
async def registrar_recepcion_orden(
    id_orden: int,
    recepcion: RecepcionCreate,
    session: Session = Depends(get_session),
    current_user: User = Depends(RoleChecker([UserRole.ADMIN, UserRole.GERENTE, UserRole.ALMACENISTA]))
):
    """
    Registra la recepción de una orden de compra (requiere permisos de almacén o gerencia)
    """
    return crud_orden_compra.registrar_recepcion(
        session,
        id_orden,
        recepcion,
        current_user.id
    )
