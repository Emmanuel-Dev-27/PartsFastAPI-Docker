from datetime import datetime
from typing import List, Optional
from sqlmodel import Session, select
from fastapi import HTTPException

from app.db.models.venta import Venta, DetalleVenta, VentaCreate
from app.db.models.catalogo import Producto
from app.db.models.cliente import Cliente
from app.crud.crud_inventario import registrar_movimiento, get_or_create_inventario
from app.crud.crud_log import registrar_log
from app.db.models.inventario import MovimientoCreate, TipoMovimiento
from app.core.notifier import send_email_notification, trigger_webhook
from app.core.exceptions import StockInsuficienteError, EntidadNoEncontradaError
import asyncio


def create_venta(session: Session, venta_in: VentaCreate, id_usuario: int) -> Venta:
    # 1. Verificar cliente si se proporcionó
    cliente = None
    if venta_in.id_cliente:
        cliente = session.get(Cliente, venta_in.id_cliente)
        if not cliente:
            raise EntidadNoEncontradaError("Cliente", venta_in.id_cliente)
    
    # 2. Crear la venta inicial para obtener ID
    venta = Venta(
        id_cliente=venta_in.id_cliente,
        id_usuario=id_usuario,
        total=0.0
    )
    session.add(venta)
    session.flush()
    
    total_venta = 0.0
    
    # 3. Procesar detalles
    for det_in in venta_in.detalles:
        producto = session.get(Producto, det_in.id_producto)
        if not producto:
            raise HTTPException(status_code=404, detail=f"Producto {det_in.id_producto} no encontrado")
        
        # Verificar stock
        inventario = get_or_create_inventario(session, producto.id)
        if inventario.cantidad_actual < det_in.cantidad:
            raise StockInsuficienteError(producto.nombre, inventario.cantidad_actual, det_in.cantidad)
        
        subtotal = det_in.cantidad * producto.precio_venta
        
        detalle = DetalleVenta(
            id_venta=venta.id,
            id_producto=producto.id,
            cantidad=det_in.cantidad,
            precio_unitario=producto.precio_venta,
            subtotal=subtotal
        )
        session.add(detalle)
        
        # 4. Descontar inventario
        movimiento = MovimientoCreate(
            id_producto=producto.id,
            tipo_movimiento=TipoMovimiento.SALIDA,
            cantidad=det_in.cantidad,
            motivo=f"Venta #{venta.id}",
            referencia=f"VENTA-{venta.id}"
        )
        registrar_movimiento(session, movimiento, id_usuario=id_usuario, commit=False)
        
        total_venta += subtotal
        
    # 5. Actualizar total de venta
    venta.total = total_venta
    session.add(venta)
    
    # 6. Sumar puntos de fidelidad (1 punto por cada 10 unidades de moneda, ejemplo)
    if cliente:
        puntos_ganados = int(total_venta // 10)
        cliente.puntos_fidelidad += puntos_ganados
        session.add(cliente)
        
    session.commit()
    session.refresh(venta)
    
    # 7. Registrar Actividad y Notificaciones
    registrar_log(
        session,
        accion="VENTA_CREADA",
        entidad="VENTA",
        id_entidad=str(venta.id),
        id_usuario=id_usuario,
        detalles={"total": venta.total, "cliente_id": venta.id_cliente}
    )
    
    # Notificaciones asíncronas (simuladas)
    if cliente and cliente.email:
        asyncio.create_task(send_email_notification(
            cliente.email,
            f"Confirmación de Compra #{venta.id}",
            f"Gracias por su compra. El total fue de {venta.total}."
        ))
    
    asyncio.create_task(trigger_webhook("venta_creada", {"venta_id": venta.id, "total": venta.total}))
    
    return venta


def get_venta(session: Session, id_venta: int) -> Venta:
    venta = session.get(Venta, id_venta)
    if not venta:
        raise HTTPException(status_code=404, detail="Venta no encontrada")
    return venta


def get_ventas(session: Session, skip: int = 0, limit: int = 100) -> List[Venta]:
    statement = select(Venta).offset(skip).limit(limit).order_by(Venta.fecha.desc())
    return list(session.exec(statement).all())


def get_ventas_cliente(session: Session, id_cliente: int) -> List[Venta]:
    statement = select(Venta).where(Venta.id_cliente == id_cliente).order_by(Venta.fecha.desc())
    return list(session.exec(statement).all())
