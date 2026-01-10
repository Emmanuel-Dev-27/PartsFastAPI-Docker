from datetime import datetime
from typing import Optional
from sqlmodel import Session, select
from fastapi import HTTPException

from app.db.models.proveedor import (
    OrdenCompra,
    DetalleOrdenCompra,
    EstadoOrdenCompra,
    OrdenCompraCreate,
    RecepcionCreate,
)
from app.db.models.catalogo import Producto
from app.crud.crud_proveedor import get_proveedor
from app.crud.crud_inventario import registrar_movimiento
from app.db.models.inventario import MovimientoCreate, TipoMovimiento


def generar_numero_orden(session: Session) -> str:
    """Genera un número de orden único"""
    # Obtener el último número de orden
    statement = select(OrdenCompra).order_by(OrdenCompra.id.desc()).limit(1)
    ultima_orden = session.exec(statement).first()
    
    if ultima_orden:
        # Extraer el número y sumar 1
        try:
            ultimo_num = int(ultima_orden.numero_orden.split("-")[1])
            nuevo_num = ultimo_num + 1
        except:
            nuevo_num = 1
    else:
        nuevo_num = 1
    
    return f"OC-{nuevo_num:06d}"


def create_orden_compra(
    session: Session,
    orden_data: OrdenCompraCreate,
    id_usuario: int
) -> OrdenCompra:
    """Crea una nueva orden de compra"""
    # Verificar que el proveedor existe
    proveedor = get_proveedor(session, orden_data.id_proveedor)
    
    # Verificar que hay detalles
    if not orden_data.detalles or len(orden_data.detalles) == 0:
        raise HTTPException(status_code=400, detail="La orden debe tener al menos un producto")
    
    # Generar número de orden
    numero_orden = generar_numero_orden(session)
    
    # Crear la orden
    orden = OrdenCompra(
        numero_orden=numero_orden,
        id_proveedor=orden_data.id_proveedor,
        fecha_esperada_entrega=orden_data.fecha_esperada_entrega,
        estado=EstadoOrdenCompra.PENDIENTE,
        id_usuario_creador=id_usuario,
        notas=orden_data.notas,
        total=0  # Se calculará después
    )
    session.add(orden)
    session.flush()  # Para obtener el ID de la orden
    
    # Crear los detalles y calcular total
    total = 0
    for detalle_data in orden_data.detalles:
        # Verificar que el producto existe
        producto = session.get(Producto, detalle_data.id_producto)
        if not producto:
            raise HTTPException(
                status_code=404,
                detail=f"Producto con ID {detalle_data.id_producto} no encontrado"
            )
        
        subtotal = detalle_data.cantidad_pedida * detalle_data.precio_unitario
        
        detalle = DetalleOrdenCompra(
            id_orden_compra=orden.id,
            id_producto=detalle_data.id_producto,
            cantidad_pedida=detalle_data.cantidad_pedida,
            precio_unitario=detalle_data.precio_unitario,
            subtotal=subtotal
        )
        session.add(detalle)
        total += subtotal
    
    # Actualizar el total de la orden
    orden.total = total
    session.add(orden)
    session.commit()
    session.refresh(orden)
    
    return orden


def get_orden_compra(session: Session, id_orden: int) -> OrdenCompra:
    """Obtiene una orden de compra por ID"""
    orden = session.get(OrdenCompra, id_orden)
    if not orden:
        raise HTTPException(status_code=404, detail="Orden de compra no encontrada")
    return orden


def get_ordenes_compra(
    session: Session,
    id_proveedor: Optional[int] = None,
    estado: Optional[EstadoOrdenCompra] = None,
    skip: int = 0,
    limit: int = 100
) -> list[OrdenCompra]:
    """Obtiene lista de órdenes de compra con filtros opcionales"""
    statement = select(OrdenCompra)
    
    if id_proveedor:
        statement = statement.where(OrdenCompra.id_proveedor == id_proveedor)
    
    if estado:
        statement = statement.where(OrdenCompra.estado == estado)
    
    statement = (
        statement
        .order_by(OrdenCompra.fecha_orden.desc())
        .offset(skip)
        .limit(limit)
    )
    
    ordenes = session.exec(statement).all()
    return list(ordenes)


def update_estado_orden(
    session: Session,
    id_orden: int,
    nuevo_estado: EstadoOrdenCompra
) -> OrdenCompra:
    """Actualiza el estado de una orden de compra"""
    orden = get_orden_compra(session, id_orden)
    
    # Validar transiciones de estado
    if orden.estado == EstadoOrdenCompra.CANCELADA:
        raise HTTPException(
            status_code=400,
            detail="No se puede cambiar el estado de una orden cancelada"
        )
    
    if orden.estado == EstadoOrdenCompra.RECIBIDA and nuevo_estado != EstadoOrdenCompra.CANCELADA:
        raise HTTPException(
            status_code=400,
            detail="No se puede cambiar el estado de una orden ya recibida"
        )
    
    orden.estado = nuevo_estado
    session.add(orden)
    session.commit()
    session.refresh(orden)
    
    return orden


def registrar_recepcion(
    session: Session,
    id_orden: int,
    recepcion_data: RecepcionCreate,
    id_usuario: int
) -> OrdenCompra:
    """Registra la recepción de una orden de compra y actualiza el inventario"""
    orden = get_orden_compra(session, id_orden)
    
    # Verificar que la orden está en estado adecuado
    if orden.estado == EstadoOrdenCompra.CANCELADA:
        raise HTTPException(status_code=400, detail="No se puede recibir una orden cancelada")
    
    if orden.estado == EstadoOrdenCompra.RECIBIDA:
        raise HTTPException(status_code=400, detail="Esta orden ya fue recibida")
    
    # Obtener los detalles de la orden
    statement = select(DetalleOrdenCompra).where(
        DetalleOrdenCompra.id_orden_compra == id_orden
    )
    detalles = session.exec(statement).all()
    
    # Procesar cada detalle de recepción
    for id_detalle, datos in recepcion_data.detalles_recepcion.items():
        cantidad_recibida = datos.cantidad_recibida
        
        # Buscar el detalle
        detalle = session.get(DetalleOrdenCompra, id_detalle)
        if not detalle or detalle.id_orden_compra != id_orden:
            raise HTTPException(
                status_code=404,
                detail=f"Detalle {id_detalle} no encontrado en esta orden"
            )
        
        if cantidad_recibida < 0:
            raise HTTPException(
                status_code=400,
                detail="La cantidad recibida no puede ser negativa"
            )
        
        if cantidad_recibida > detalle.cantidad_pedida:
            raise HTTPException(
                status_code=400,
                detail=f"La cantidad recibida ({cantidad_recibida}) no puede ser mayor a la pedida ({detalle.cantidad_pedida})"
            )
        
        # Actualizar cantidad recibida
        detalle.cantidad_recibida = cantidad_recibida
        session.add(detalle)
        
        # Actualizar precio de venta del producto si se proporciona
        if datos.nuevo_precio_venta is not None:
            producto = session.get(Producto, detalle.id_producto)
            if producto:
                producto.precio_venta = datos.nuevo_precio_venta
                session.add(producto)
        
        # Registrar entrada en inventario
        if cantidad_recibida > 0:
            movimiento_crear = MovimientoCreate(
                id_producto=detalle.id_producto,
                tipo_movimiento=TipoMovimiento.ENTRADA,
                cantidad=cantidad_recibida,
                motivo=f"Recepción de orden de compra {orden.numero_orden}",
                referencia=orden.numero_orden
            )
            # Registramos el movimiento sin hacer commit aún
            registrar_movimiento(session, movimiento_crear, id_usuario, commit=False)
    
    # Actualizar estado de la orden
    orden.estado = EstadoOrdenCompra.RECIBIDA
    orden.fecha_recepcion = datetime.now()
    session.add(orden)
    
    # Commit final de TODO el proceso
    session.commit()
    session.refresh(orden)
    
    return orden


def get_detalles_orden(session: Session, id_orden: int) -> list[dict]:
    """Obtiene los detalles de una orden con información de productos"""
    orden = get_orden_compra(session, id_orden)
    
    statement = (
        select(DetalleOrdenCompra, Producto)
        .join(Producto, DetalleOrdenCompra.id_producto == Producto.id)
        .where(DetalleOrdenCompra.id_orden_compra == id_orden)
        .order_by(Producto.nombre)
    )
    
    results = session.exec(statement).all()
    
    detalles = []
    for detalle, producto in results:
        detalles.append({
            "id_detalle": detalle.id,
            "id_producto": producto.id,
            "nombre_producto": producto.nombre,
            "sku": producto.sku,
            "cantidad_pedida": detalle.cantidad_pedida,
            "cantidad_recibida": detalle.cantidad_recibida,
            "precio_unitario": detalle.precio_unitario,
            "subtotal": detalle.subtotal
        })
    
    return detalles
