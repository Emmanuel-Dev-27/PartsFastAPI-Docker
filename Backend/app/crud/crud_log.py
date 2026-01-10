from typing import Optional, List, Any, Dict
from sqlmodel import Session, select, desc
from app.db.models.log import LogActividad


def registrar_log(
    session: Session,
    accion: str,
    entidad: str,
    id_entidad: Optional[str] = None,
    id_usuario: Optional[int] = None,
    detalles: Optional[Dict[str, Any]] = None,
    ip_address: Optional[str] = None,
    commit: bool = True
):
    """Registra un evento en la tabla de auditoría"""
    log = LogActividad(
        accion=accion,
        entidad=entidad,
        id_entidad=id_entidad,
        id_usuario=id_usuario,
        detalles=detalles or {},
        ip_address=ip_address
    )
    session.add(log)
    if commit:
        session.commit()
    else:
        session.flush()
    return log


def listar_logs(
    session: Session,
    skip: int = 0,
    limit: int = 100,
    id_usuario: Optional[int] = None,
    entidad: Optional[str] = None,
    accion: Optional[str] = None
):
    """Consulta el historial de logs con filtros"""
    statement = select(LogActividad).order_by(desc(LogActividad.fecha))
    
    if id_usuario:
        statement = statement.where(LogActividad.id_usuario == id_usuario)
    if entidad:
        statement = statement.where(LogActividad.entidad == entidad)
    if accion:
        statement = statement.where(LogActividad.accion == accion)
        
    statement = statement.offset(skip).limit(limit)
    return session.exec(statement).all()
