from fastapi import HTTPException, status
from typing import Any, Dict, Optional

class BusinessError(Exception):
    """Excepción base para errores de lógica de negocio"""
    def __init__(self, code: str, message: str, details: Optional[Dict[str, Any]] = None, status_code: int = 400):
        self.code = code
        self.message = message
        self.details = details or {}
        self.status_code = status_code
        super().__init__(self.message)

class StockInsuficienteError(BusinessError):
    def __init__(self, producto_nombre: str, disponible: int, solicitado: int):
        super().__init__(
            code="STOCK_INSUFICIENTE",
            message=f"No hay suficiente stock para {producto_nombre}",
            details={"disponible": disponible, "solicitado": solicitado},
            status_code=status.HTTP_400_BAD_REQUEST
        )

class EntidadNoEncontradaError(BusinessError):
    def __init__(self, entidad: str, id_entidad: Any):
        super().__init__(
            code="NO_ENCONTRADO",
            message=f"{entidad} con ID {id_entidad} no existe",
            status_code=status.HTTP_404_NOT_FOUND
        )

class ValidacionError(BusinessError):
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            code="ERROR_VALIDACION",
            message=message,
            details=details,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY
        )
