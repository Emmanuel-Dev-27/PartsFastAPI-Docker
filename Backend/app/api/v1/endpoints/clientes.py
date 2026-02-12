from typing import List, Optional
from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.db.session import get_session
from app.db.models.cliente import ClienteRead, ClienteCreate, ClienteUpdate
from app.db.models.auth import User, UserRole
from app.crud import crud_cliente, crud_venta
from app.auth.security import get_current_user, RoleChecker

router = APIRouter(prefix="/clientes", tags=["clientes"])


@router.post("", response_model=ClienteRead)
async def crear_cliente(
    cliente: ClienteCreate,
    session: Session = Depends(get_session),
    current_user: User = Depends(RoleChecker([UserRole.ADMIN, UserRole.GERENTE, UserRole.VENDEDOR]))
):
    """Crea un nuevo cliente (requiere sesión y rol operativo)"""
    return crud_cliente.create_cliente(session, cliente)


@router.get("", response_model=List[ClienteRead])
async def listar_clientes(
    q: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    session: Session = Depends(get_session)
):
    """Lista todos los clientes o busca por nombre/email"""
    return crud_cliente.get_clientes(session, skip, limit, q)


@router.get("/{id_cliente}", response_model=ClienteRead)
async def obtener_cliente(
    id_cliente: int,
    session: Session = Depends(get_session)
):
    """Obtiene un cliente por ID"""
    return crud_cliente.get_cliente(session, id_cliente)


@router.put("/{id_cliente}", response_model=ClienteRead)
async def actualizar_cliente(
    id_cliente: int,
    cliente_data: ClienteUpdate,
    session: Session = Depends(get_session),
    current_user: User = Depends(RoleChecker([UserRole.ADMIN, UserRole.GERENTE, UserRole.VENDEDOR]))
):
    """Actualiza un cliente"""
    return crud_cliente.update_cliente(session, id_cliente, cliente_data)


from app.db.models.venta import VentaRead, VentaReadWithDetails

@router.get("/{id_cliente}/historial", response_model=List[VentaReadWithDetails])
async def obtener_historial_cliente(
    id_cliente: int,
    session: Session = Depends(get_session)
):
    """Obtiene el historial de compras de un cliente"""
    # Verificar que el cliente existe
    crud_cliente.get_cliente(session, id_cliente)
    return crud_venta.get_ventas_cliente(session, id_cliente)
