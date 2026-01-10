from datetime import datetime
from typing import Optional
from sqlmodel import Session, select
from fastapi import HTTPException

from app.db.models.catalogo import Producto
from app.crud.crud_log import registrar_log
from app.core.notifier import send_email_notification
from app.core.exceptions import StockInsuficienteError, EntidadNoEncontradaError, ValidacionError
import asyncio

from app.db.models.inventario import (
    Inventario,
    MovimientoInventario,
    TipoMovimiento,
    AlertaStock,
    EstadoAlerta,
    MovimientoCreate,
)


def get_or_create_inventario(session: Session, id_producto: int) -> Inventario:
    """Obtiene o crea el registro de inventario para un producto"""
    # Verificar que el producto existe
    producto = session.get(Producto, id_producto)
    if not producto:
        raise EntidadNoEncontradaError("Producto", id_producto)
    
    # Buscar inventario existente
    statement = select(Inventario).where(Inventario.id_producto == id_producto)
    inventario = session.exec(statement).first()
    
    if not inventario:
        # Crear inventario con stock inicial 0
        inventario = Inventario(
            id_producto=id_producto,
            cantidad_actual=0,
            ultima_actualizacion=datetime.now()
        )
        session.add(inventario)
        session.flush()
    
    return inventario


def get_stock_producto(session: Session, id_producto: int) -> int:
    """Obtiene el stock actual de un producto"""
    inventario = get_or_create_inventario(session, id_producto)
    return inventario.cantidad_actual


def registrar_movimiento(
    session: Session,
    movimiento_data: MovimientoCreate,
    id_usuario: Optional[int] = None,
    commit: bool = True
) -> MovimientoInventario:
    """Registra un movimiento de inventario y actualiza el stock"""
    inventario = get_or_create_inventario(session, movimiento_data.id_producto)
    
    cantidad_anterior = inventario.cantidad_actual
    
    # Calcular nueva cantidad según tipo de movimiento
    if movimiento_data.tipo_movimiento in [TipoMovimiento.ENTRADA, TipoMovimiento.DEVOLUCION]:
        cantidad_nueva = cantidad_anterior + abs(movimiento_data.cantidad)
    elif movimiento_data.tipo_movimiento == TipoMovimiento.SALIDA:
        if cantidad_anterior < abs(movimiento_data.cantidad):
            producto = session.get(Producto, movimiento_data.id_producto)
            raise StockInsuficienteError(producto.nombre, cantidad_anterior, abs(movimiento_data.cantidad))
        cantidad_nueva = cantidad_anterior - abs(movimiento_data.cantidad)
    elif movimiento_data.tipo_movimiento == TipoMovimiento.AJUSTE:
        # Para ajustes, la cantidad puede ser el nuevo valor total
        cantidad_nueva = movimiento_data.cantidad
    else:
        raise ValidacionError("Tipo de movimiento no válido")
    
    # Crear el movimiento
    movimiento = MovimientoInventario(
        id_producto=movimiento_data.id_producto,
        id_inventario=inventario.id,
        tipo_movimiento=movimiento_data.tipo_movimiento,
        cantidad=movimiento_data.cantidad,
        cantidad_anterior=cantidad_anterior,
        cantidad_nueva=cantidad_nueva,
        motivo=movimiento_data.motivo,
        referencia=movimiento_data.referencia,
        id_usuario=id_usuario,
        fecha_movimiento=datetime.now()
    )
    
    # Actualizar inventario
    inventario.cantidad_actual = cantidad_nueva
    inventario.ultima_actualizacion = datetime.now()
    
    session.add(movimiento)
    session.add(inventario)
    
    if commit:
        session.commit()
        session.refresh(movimiento)
        # Verificar si se debe crear alerta de stock bajo
        verificar_stock_bajo(session, movimiento_data.id_producto)
    else:
        session.flush()

    # Registrar Actividad (nota: registrar_log también hace commit, 
    # por ahora lo dejamos así o lo hacemos opcional también)
    registrar_log(
        session,
        accion=f"STOCK_{movimiento_data.tipo_movimiento}",
        entidad="PRODUCTO",
        id_entidad=str(movimiento_data.id_producto),
        id_usuario=id_usuario,
        detalles={
            "tipo": movimiento_data.tipo_movimiento,
            "cantidad": movimiento_data.cantidad,
            "anterior": cantidad_anterior,
            "nueva": cantidad_nueva
        },
        commit=commit
    )
    
    return movimiento


def get_historial_movimientos(
    session: Session,
    id_producto: int,
    limit: int = 50,
    offset: int = 0
) -> list[MovimientoInventario]:
    """Obtiene el historial de movimientos de un producto (paginado)"""
    statement = (
        select(MovimientoInventario)
        .where(MovimientoInventario.id_producto == id_producto)
        .order_by(MovimientoInventario.fecha_movimiento.desc())
        .offset(offset)
        .limit(limit)
    )
    movimientos = session.exec(statement).all()
    return list(movimientos)


def get_productos_stock_bajo(session: Session) -> list[dict]:
    """Obtiene productos con stock por debajo del mínimo"""
    statement = """
        SELECT p.id, p.nombre, p.sku, i.cantidad_actual, p.stock_minimo
        FROM producto p
        LEFT JOIN inventario i ON p.id = i.id_producto
        WHERE COALESCE(i.cantidad_actual, 0) < p.stock_minimo
        ORDER BY p.nombre
    """
    
    # Usando SQLModel de forma más compatible
    from sqlalchemy import text
    result = session.exec(text(statement))
    
    productos_bajo_stock = []
    for row in result:
        productos_bajo_stock.append({
            "id": row[0],
            "nombre": row[1],
            "sku": row[2],
            "cantidad_actual": row[3] or 0,
            "stock_minimo": row[4]
        })
    
    return productos_bajo_stock


def ajustar_stock(
    session: Session,
    id_producto: int,
    nueva_cantidad: int,
    motivo: str,
    id_usuario: Optional[int] = None
) -> MovimientoInventario:
    """Realiza un ajuste manual de stock"""
    if nueva_cantidad < 0:
        raise ValidacionError("La cantidad no puede ser negativa")
    
    movimiento_data = MovimientoCreate(
        id_producto=id_producto,
        tipo_movimiento=TipoMovimiento.AJUSTE,
        cantidad=nueva_cantidad,
        motivo=motivo,
        referencia="AJUSTE-MANUAL"
    )
    
    return registrar_movimiento(session, movimiento_data, id_usuario)


def verificar_stock_bajo(session: Session, id_producto: int) -> None:
    """Verifica si un producto está bajo stock mínimo y crea alerta si es necesario"""
    producto = session.get(Producto, id_producto)
    if not producto:
        return
    
    inventario = get_or_create_inventario(session, id_producto)
    
    # Verificar si ya existe una alerta activa
    statement = select(AlertaStock).where(
        AlertaStock.id_producto == id_producto,
        AlertaStock.estado == EstadoAlerta.ACTIVA
    )
    alerta_existente = session.exec(statement).first()
    
    if inventario.cantidad_actual < producto.stock_minimo:
        # Stock bajo - crear alerta si no existe
        if not alerta_existente:
            alerta = AlertaStock(
                id_producto=id_producto,
                cantidad_actual=inventario.cantidad_actual,
                stock_minimo=producto.stock_minimo,
                estado=EstadoAlerta.ACTIVA,
                fecha_creacion=datetime.now()
            )
            session.add(alerta)
            session.flush() # Guardamos pero no persistimos aún
            
            # Notificar Alerta de Stock Bajo
            asyncio.create_task(send_email_notification(
                "admin@autopartes.com",
                f"ALERTA: Stock Bajo - {producto.nombre}",
                f"El producto {producto.nombre} (SKU: {producto.sku}) ha bajado a {inventario.cantidad_actual} unidades. Mínimo: {producto.stock_minimo}"
            ))
    else:
        # Stock suficiente - resolver alerta si existe
        if alerta_existente:
            alerta_existente.estado = EstadoAlerta.RESUELTA
            alerta_existente.fecha_resolucion = datetime.now()
            session.add(alerta_existente)
            session.flush()


def get_alertas_activas(session: Session) -> list[AlertaStock]:
    """Obtiene todas las alertas de stock activas"""
    statement = (
        select(AlertaStock)
        .where(AlertaStock.estado == EstadoAlerta.ACTIVA)
        .order_by(AlertaStock.fecha_creacion.desc())
    )
    alertas = session.exec(statement).all()
    return list(alertas)


def resolver_alerta(
    session: Session,
    id_alerta: int,
    id_usuario: Optional[int] = None,
    notas: Optional[str] = None
) -> AlertaStock:
    """Marca una alerta como resuelta"""
    alerta = session.get(AlertaStock, id_alerta)
    if not alerta:
        raise EntidadNoEncontradaError("Alerta", id_alerta)
    
    alerta.estado = EstadoAlerta.RESUELTA
    alerta.fecha_resolucion = datetime.now()
    alerta.id_usuario_resolucion = id_usuario
    if notas:
        alerta.notas = notas
    
    session.add(alerta)
    session.commit()
    session.refresh(alerta)
    
    return alerta
