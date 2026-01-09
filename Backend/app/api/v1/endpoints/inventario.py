from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session

from app.db.session import get_session
from app.db.models.inventario import (
    InventarioRead,
    MovimientoCreate,
    MovimientoRead,
    AlertaStockRead,
)
from app.crud import crud_inventario
from app.auth.security import get_current_user, RoleChecker
from app.db.models.auth import User, UserRole

router = APIRouter(prefix="/inventario", tags=["inventario"])


@router.get("/stock/{id_producto}", response_model=int)
async def consultar_stock(
    id_producto: int,
    session: Session = Depends(get_session)
):
    """Consulta el stock actual de un producto"""
    return crud_inventario.get_stock_producto(session, id_producto)


@router.get("/stock/{id_producto}/detalle", response_model=InventarioRead)
async def consultar_inventario_detalle(
    id_producto: int,
    session: Session = Depends(get_session)
):
    """Consulta el inventario completo de un producto"""
    inventario = crud_inventario.get_or_create_inventario(session, id_producto)
    return inventario


@router.get("/productos/stock-bajo")
async def listar_productos_stock_bajo(
    session: Session = Depends(get_session)
):
    """Lista todos los productos con stock por debajo del mínimo"""
    return crud_inventario.get_productos_stock_bajo(session)


@router.post("/movimiento", response_model=MovimientoRead)
async def registrar_movimiento(
    movimiento: MovimientoCreate,
    session: Session = Depends(get_session),
    current_user: User = Depends(RoleChecker([UserRole.ADMIN, UserRole.GERENTE, UserRole.ALMACENISTA]))
):
    """Registra un movimiento de inventario (requiere permisos de almacén)"""
    return crud_inventario.registrar_movimiento(
        session,
        movimiento,
        id_usuario=current_user.id
    )


@router.get("/movimientos/{id_producto}", response_model=list[MovimientoRead])
async def obtener_historial_movimientos(
    id_producto: int,
    limit: int = 50,
    offset: int = 0,
    session: Session = Depends(get_session),
    current_user: User = Depends(RoleChecker([UserRole.ADMIN, UserRole.GERENTE, UserRole.ALMACENISTA]))
):
    """Obtiene el historial de movimientos de un producto (paginado)"""
    return crud_inventario.get_historial_movimientos(session, id_producto, limit, offset)


@router.post("/ajuste", response_model=MovimientoRead)
async def ajustar_stock(
    id_producto: int,
    nueva_cantidad: int,
    motivo: str,
    session: Session = Depends(get_session),
    current_user: User = Depends(RoleChecker([UserRole.ADMIN, UserRole.GERENTE]))
):
    """Realiza un ajuste manual de stock (solo administradores o gerentes)"""
    return crud_inventario.ajustar_stock(
        session,
        id_producto,
        nueva_cantidad,
        motivo,
        id_usuario=current_user.id
    )


@router.get("/alertas", response_model=list[AlertaStockRead])
async def obtener_alertas_activas(
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """Obtiene todas las alertas de stock activas (requiere inicio de sesión)"""
    return crud_inventario.get_alertas_activas(session)


@router.post("/alertas/{id_alerta}/resolver", response_model=AlertaStockRead)
async def resolver_alerta(
    id_alerta: int,
    notas: Optional[str] = None,
    session: Session = Depends(get_session),
    current_user: User = Depends(RoleChecker([UserRole.ADMIN, UserRole.GERENTE, UserRole.ALMACENISTA]))
):
    """Marca una alerta como resuelta (requiere permisos de almacén)"""
    return crud_inventario.resolver_alerta(
        session,
        id_alerta,
        id_usuario=current_user.id,
        notas=notas
    )
