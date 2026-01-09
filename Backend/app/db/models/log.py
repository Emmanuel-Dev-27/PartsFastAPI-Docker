from datetime import datetime
from typing import Optional, Any, Dict
from sqlmodel import Field, SQLModel, JSON, Column


class LogActividad(SQLModel, table=True):
    """Registro de auditoría para acciones del sistema"""
    id: Optional[int] = Field(default=None, primary_key=True)
    fecha: datetime = Field(default_factory=datetime.now, index=True)
    id_usuario: Optional[int] = Field(default=None, foreign_key="user.id", index=True)
    accion: str = Field(index=True)  # Ej: "VENTA_CREADA", "STOCK_AJUSTADO", "LOGIN"
    entidad: str = Field(index=True) # Ej: "VENTA", "PRODUCTO", "USUARIO"
    id_entidad: Optional[str] = None # ID de la entidad afectada
    detalles: Dict[str, Any] = Field(default_factory=dict, sa_column=Column(JSON))
    ip_address: Optional[str] = None
