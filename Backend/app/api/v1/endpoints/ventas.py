from typing import List
from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.db.session import get_session
from app.db.models.venta import VentaRead, VentaCreate
from app.db.models.auth import User, UserRole
from app.crud import crud_venta
from app.auth.security import get_current_user, RoleChecker

router = APIRouter(prefix="/ventas", tags=["ventas"])


@router.post("", response_model=VentaRead)
async def registrar_venta(
    venta: VentaCreate,
    session: Session = Depends(get_session),
    current_user: User = Depends(RoleChecker([UserRole.ADMIN, UserRole.GERENTE, UserRole.VENDEDOR]))
):
    """Registra una nueva venta, descuenta stock y suma puntos al cliente"""
    return crud_venta.create_venta(session, venta, current_user.id)


@router.get("", response_model=List[VentaRead])
async def listar_ventas(
    skip: int = 0,
    limit: int = 100,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """Lista todas las ventas (requiere inicio de sesión)"""
    return crud_venta.get_ventas(session, skip, limit)


@router.get("/{id_venta}", response_model=VentaRead)
async def obtener_venta(
    id_venta: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """Obtiene una venta por ID"""
    return crud_venta.get_venta(session, id_venta)
