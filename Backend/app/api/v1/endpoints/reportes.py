from typing import List, Dict, Any
from fastapi import APIRouter, Depends, Query
from sqlmodel import Session

from app.db.session import get_session
from app.db.models.auth import User, UserRole
from app.crud import crud_reporte
from app.auth.security import get_current_user, RoleChecker

router = APIRouter(prefix="/reportes", tags=["reportes"])


@router.get("/ventas", response_model=List[Dict[str, Any]])
async def reporte_ventas_periodo(
    periodo: str = Query("diario", enum=["diario", "semanal", "mensual"]),
    session: Session = Depends(get_session),
    current_user: User = Depends(RoleChecker([UserRole.ADMIN, UserRole.GERENTE]))
):
    """Obtiene reporte de ventas por periodo (requiere permisos de gerencia)"""
    return crud_reporte.get_ventas_por_periodo(session, periodo)


@router.get("/productos-top", response_model=List[Dict[str, Any]])
async def reporte_productos_top(
    limit: int = 10,
    session: Session = Depends(get_session),
    current_user: User = Depends(RoleChecker([UserRole.ADMIN, UserRole.GERENTE]))
):
    """Obtiene el top de productos más vendidos (requiere permisos de gerencia)"""
    return crud_reporte.get_top_productos_vendidos(session, limit)


@router.get("/inventario-analisis", response_model=List[Dict[str, Any]])
async def reporte_inventario_rotacion(
    session: Session = Depends(get_session),
    current_user: User = Depends(RoleChecker([UserRole.ADMIN, UserRole.GERENTE]))
):
    """Analiza la rotación de inventario (requiere permisos de gerencia)"""
    return crud_reporte.get_analisis_rotacion_inventario(session)


@router.get("/financiero", response_model=Dict[str, Any])
async def reporte_financiero(
    session: Session = Depends(get_session),
    current_user: User = Depends(RoleChecker([UserRole.ADMIN, UserRole.GERENTE]))
):
    """Obtiene resumen financiero: ingresos, costos y ganancias (requiere permisos de gerencia)"""
    return crud_reporte.get_reporte_financiero(session)
