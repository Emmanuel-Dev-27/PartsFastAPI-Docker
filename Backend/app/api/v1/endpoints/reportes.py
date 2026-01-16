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


@router.get("/inventario-resumen", response_model=List[Dict[str, Any]])
async def reporte_inventario_resumen(
    dias: int = Query(30, ge=1, le=365),
    session: Session = Depends(get_session),
    current_user: User = Depends(RoleChecker([UserRole.ADMIN, UserRole.GERENTE]))
):
    """Resumen de movimientos de inventario por tipo (requiere permisos de gerencia)"""
    return crud_reporte.get_movimientos_inventario_resumen(session, dias)


@router.get("/proveedores-desempeño", response_model=List[Dict[str, Any]])
async def reporte_proveedores_desempeño(
    session: Session = Depends(get_session),
    current_user: User = Depends(RoleChecker([UserRole.ADMIN, UserRole.GERENTE]))
):
    """Análisis de desempeño de proveedores (requiere permisos de gerencia)"""
    return crud_reporte.get_analisis_desempeño_proveedores(session)


@router.get("/productos-compras-top", response_model=List[Dict[str, Any]])
async def reporte_productos_compras_top(
    limit: int = 10,
    session: Session = Depends(get_session),
    current_user: User = Depends(RoleChecker([UserRole.ADMIN, UserRole.GERENTE]))
):
    """Top productos más comprados vía Órdenes de Compra (requiere permisos de gerencia)"""
    return crud_reporte.get_top_productos_comprados(session, limit)


@router.get("/resumen", response_model=Dict[str, Any])
async def reporte_resumen_dashboard(
    session: Session = Depends(get_session),
    current_user: User = Depends(RoleChecker([UserRole.ADMIN, UserRole.GERENTE]))
):
    """Resumen rápido para las tarjetas del dashboard"""
    return crud_reporte.get_resumen_dashboard(session)


@router.get("/destacados", response_model=Dict[str, Any])
async def reporte_productos_destacados(
    session: Session = Depends(get_session),
    current_user: User = Depends(RoleChecker([UserRole.ADMIN, UserRole.GERENTE]))
):
    """Productos estrella en cantidad e ingresos"""
    return crud_reporte.get_productos_destacados(session)
@router.get("/alertas-activas", response_model=List[Dict[str, Any]])
async def reporte_alertas_activas(
    limit: int = Query(5, ge=1, le=20),
    session: Session = Depends(get_session),
    current_user: User = Depends(RoleChecker([UserRole.ADMIN, UserRole.GERENTE]))
):
    """Obtiene las alertas de stock bajo más recientes"""
    return crud_reporte.get_alertas_recientes(session, limit)
