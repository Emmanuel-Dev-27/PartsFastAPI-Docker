from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlmodel import Session

from app.db.session import get_session
from app.db.models.auth import User, UserRole
from app.db.models.log import LogActividad
from app.crud import crud_log
from app.auth.security import RoleChecker

router = APIRouter(prefix="/logs", tags=["log-auditoria"])


@router.get("/")
async def listar_actividad_sistema(
    skip: int = 0,
    limit: int = 100,
    id_usuario: Optional[int] = None,
    entidad: Optional[str] = None,
    accion: Optional[str] = None,
    session: Session = Depends(get_session),
    current_user: User = Depends(RoleChecker([UserRole.ADMIN]))
):
    """
    Obtiene el registro de actividad del sistema (Solo para administradores)
    """
    return crud_log.listar_logs(
        session, 
        skip=skip, 
        limit=limit, 
        id_usuario=id_usuario, 
        entidad=entidad, 
        accion=accion
    )
