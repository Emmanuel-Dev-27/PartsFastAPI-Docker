from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session

from app.db.session import get_session
from app.db.models.proveedor import (
    ProveedorCreate,
    ProveedorRead,
    ProveedorUpdate,
    ProductoProveedorCreate,
)
from app.crud import crud_proveedor
from app.auth.security import get_current_user, RoleChecker
from app.db.models.auth import User, UserRole

router = APIRouter(prefix="/proveedores", tags=["proveedores"])


@router.post("", response_model=ProveedorRead)
async def crear_proveedor(
    proveedor: ProveedorCreate,
    session: Session = Depends(get_session),
    current_user: User = Depends(RoleChecker([UserRole.ADMIN, UserRole.GERENTE]))
):
    """Crea un nuevo proveedor (requiere permisos de gerencia)"""
    return crud_proveedor.create_proveedor(session, proveedor)


@router.get("", response_model=list[ProveedorRead])
async def listar_proveedores(
    skip: int = 0,
    limit: int = 100,
    activos_only: bool = True,
    session: Session = Depends(get_session)
):
    """Lista todos los proveedores (paginado)"""
    return crud_proveedor.get_proveedores(session, skip, limit, activos_only)


@router.get("/{id_proveedor}", response_model=ProveedorRead)
async def obtener_proveedor(
    id_proveedor: int,
    session: Session = Depends(get_session)
):
    """Obtiene un proveedor por ID"""
    return crud_proveedor.get_proveedor(session, id_proveedor)


@router.put("/{id_proveedor}", response_model=ProveedorRead)
async def actualizar_proveedor(
    id_proveedor: int,
    proveedor_data: ProveedorUpdate,
    session: Session = Depends(get_session),
    current_user: User = Depends(RoleChecker([UserRole.ADMIN, UserRole.GERENTE]))
):
    """Actualiza un proveedor (requiere permisos de gerencia)"""
    return crud_proveedor.update_proveedor(session, id_proveedor, proveedor_data)


@router.delete("/{id_proveedor}", response_model=ProveedorRead)
async def desactivar_proveedor(
    id_proveedor: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(RoleChecker([UserRole.ADMIN, UserRole.GERENTE]))
):
    """Desactiva un proveedor (requiere permisos de gerencia)"""
    return crud_proveedor.delete_proveedor(session, id_proveedor)


@router.post("/{id_proveedor}/productos")
async def asignar_producto(
    id_proveedor: int,
    asignacion: ProductoProveedorCreate,
    session: Session = Depends(get_session),
    current_user: User = Depends(RoleChecker([UserRole.ADMIN, UserRole.GERENTE]))
):
    """Asigna un producto a un proveedor (requiere permisos de gerencia)"""
    # Asegurar que el id_proveedor coincida
    if asignacion.id_proveedor != id_proveedor:
        raise HTTPException(
            status_code=400,
            detail="El ID del proveedor no coincide con la URL"
        )
    return crud_proveedor.asignar_producto_proveedor(session, asignacion)


@router.get("/{id_proveedor}/productos")
async def listar_productos_proveedor(
    id_proveedor: int,
    session: Session = Depends(get_session)
):
    """Lista todos los productos de un proveedor"""
    return crud_proveedor.get_productos_por_proveedor(session, id_proveedor)
