from datetime import datetime, timedelta
from typing import List, Dict, Any
from sqlmodel import Session, select, func, desc
from app.db.models.venta import Venta, DetalleVenta
from app.db.models.catalogo import Producto
from app.db.models.inventario import MovimientoInventario, TipoMovimiento, Inventario, AlertaStock, EstadoAlerta
from app.db.models.cliente import Cliente
from app.db.models.proveedor import ProductoProveedor, Proveedor, OrdenCompra, DetalleOrdenCompra


def get_ventas_por_periodo(session: Session, periodo: str = "diario") -> List[Dict[str, Any]]:
    """
    Obtiene el resumen de ventas agrupado por el período especificado.
    periodo: 'diario', 'semanal', 'mensual'
    """
    if periodo == "diario":
        # Ventas de los últimos 30 días agrupadas por día
        dias_atras = 30
        grouper = func.to_char(Venta.fecha, 'YYYY-MM-DD')
    elif periodo == "semanal":
        # Ventas de las últimas 12 semanas
        dias_atras = 7 * 12
        grouper = func.to_char(Venta.fecha, 'IYYY-"W"IW')  # ISO week
    else:  # mensual
        # Ventas de los últimos 12 meses
        dias_atras = 365
        grouper = func.to_char(Venta.fecha, 'YYYY-MM')
    
    fecha_inicio = datetime.now() - timedelta(days=dias_atras)
    
    statement = (
        select(
            grouper.label("fecha"), 
            func.sum(Venta.total).label("total"), 
            func.count(Venta.id.distinct()).label("cantidad"),
            func.sum(DetalleVenta.cantidad * ProductoProveedor.precio_compra).label("costo")
        )
        .join(DetalleVenta, DetalleVenta.id_venta == Venta.id)
        .join(ProductoProveedor, (ProductoProveedor.id_producto == DetalleVenta.id_producto), isouter=True)
        .where(Venta.fecha >= fecha_inicio)
        .group_by("fecha")
        .order_by("fecha")
    )
    
    results = session.exec(statement).all()
    
    # Procesamos resultados para asegurar que si no hay costo (None), sea 0
    return [
        {
            "periodo": r.fecha, 
            "total": float(r.total), 
            "beneficio": float(r.total - (r.costo or 0)),
            "ventas_count": r.cantidad
        } for r in results
    ]


def get_top_productos_vendidos(session: Session, limit: int = 10) -> List[Dict[str, Any]]:
    """
    Obtiene el top N de productos más vendidos por cantidad.
    """
    statement = (
        select(
            Producto.id,
            Producto.nombre,
            Producto.sku,
            func.sum(DetalleVenta.cantidad).label("total_vendido"),
            func.sum(DetalleVenta.subtotal).label("total_ingresos")
        )
        .join(DetalleVenta, DetalleVenta.id_producto == Producto.id)
        .group_by(Producto.id)
        .order_by(desc("total_vendido"))
        .limit(limit)
    )
    
    results = session.exec(statement).all()
    return [
        {
            "id": r.id,
            "nombre": r.nombre,
            "sku": r.sku,
            "cantidad": r.total_vendido,
            "ingresos": r.total_ingresos
        } for r in results
    ]


def get_analisis_rotacion_inventario(session: Session) -> List[Dict[str, Any]]:
    """
    Analiza la rotación de inventario: salidas vs stock actual.
    """
    # Obtenemos salidas de los últimos 30 días
    fecha_inicio = datetime.now() - timedelta(days=30)
    
    statement = (
        select(
            Producto.id,
            Producto.nombre,
            func.sum(MovimientoInventario.cantidad).label("total_salidas")
        )
        .join(MovimientoInventario, MovimientoInventario.id_producto == Producto.id)
        .where(MovimientoInventario.tipo_movimiento == TipoMovimiento.SALIDA)
        .where(MovimientoInventario.fecha_movimiento >= fecha_inicio)
        .group_by(Producto.id)
        .order_by(desc("total_salidas"))
    )
    
    results = session.exec(statement).all()
    return [
        {
            "id": r.id, 
            "nombre": r.nombre, 
            "salidas_30d": r.total_salidas
        } for r in results
    ]


def get_reporte_financiero(session: Session) -> Dict[str, Any]:
    """
    Calcula ingresos, costos estimados y beneficios.
    """
    # 1. Ingresos totales (Ventas)
    total_ingresos = session.exec(select(func.sum(Venta.total))).one() or 0.0
    
    # 2. Costos estimados (basados en ProductoProveedor.precio_compra)
    # Nota: Usamos el precio del proveedor principal si existe, sino el primero encontrado
    statement_costos = (
        select(func.sum(DetalleVenta.cantidad * ProductoProveedor.precio_compra))
        .join(ProductoProveedor, ProductoProveedor.id_producto == DetalleVenta.id_producto)
        .where(ProductoProveedor.es_proveedor_principal == True)
    )
    total_costos = session.exec(statement_costos).one() or 0.0
    
    # 3. Ganancia
    ganancia = total_ingresos - total_costos
    margen = (ganancia / total_ingresos * 100) if total_ingresos > 0 else 0.0
    
    return {
        "total_ingresos": total_ingresos,
        "total_costos_estimados": total_costos,
        "ganancia_bruta": ganancia,
        "margen_porcentaje": round(margen, 2)
    }


def get_movimientos_inventario_resumen(session: Session, dias: int = 30) -> List[Dict[str, Any]]:
    """
    Resumen de movimientos de inventario agrupados por tipo en un periodo.
    """
    fecha_inicio = datetime.now() - timedelta(days=dias)
    
    statement = (
        select(
            MovimientoInventario.tipo_movimiento,
            func.count(MovimientoInventario.id).label("total_movimientos"),
            func.sum(func.abs(MovimientoInventario.cantidad)).label("total_unidades")
        )
        .where(MovimientoInventario.fecha_movimiento >= fecha_inicio)
        .group_by(MovimientoInventario.tipo_movimiento)
    )
    
    results = session.exec(statement).all()
    return [
        {
            "tipo": r.tipo_movimiento,
            "movimientos": r.total_movimientos,
            "unidades": r.total_unidades
        } for r in results
    ]


def get_analisis_desempeño_proveedores(session: Session) -> List[Dict[str, Any]]:
    """
    Analiza el desempeño de los proveedores basado en órdenes de compra.
    """
    statement = (
        select(
            Proveedor.id,
            Proveedor.nombre,
            func.count(OrdenCompra.id).label("total_ordenes"),
            func.sum(OrdenCompra.total).label("monto_total")
        )
        .join(OrdenCompra, OrdenCompra.id_proveedor == Proveedor.id)
        .group_by(Proveedor.id)
        .order_by(desc("total_ordenes"))
    )
    
    results = session.exec(statement).all()
    return [
        {
            "id": r.id,
            "nombre": r.nombre,
            "ordenes": r.total_ordenes,
            "monto": r.monto_total
        } for r in results
    ]


def get_top_productos_comprados(session: Session, limit: int = 10) -> List[Dict[str, Any]]:
    """
    Obtiene los productos que más se han abastecido vía Órdenes de Compra.
    """
    statement = (
        select(
            Producto.id,
            Producto.nombre,
            func.sum(DetalleOrdenCompra.cantidad_pedida).label("total_pedida"),
            func.sum(DetalleOrdenCompra.subtotal).label("total_invertido")
        )
        .join(DetalleOrdenCompra, DetalleOrdenCompra.id_producto == Producto.id)
        .group_by(Producto.id)
        .order_by(desc("total_pedida"))
        .limit(limit)
    )
    
    results = session.exec(statement).all()
    return [
        {
            "id": r.id,
            "nombre": r.nombre,
            "cantidad_abastecida": r.total_pedida,
            "total_invertido": r.total_invertido
        } for r in results
    ]
def get_resumen_dashboard(session: Session) -> Dict[str, Any]:
    """Obtiene métricas rápidas para las tarjetas del dashboard"""
    ahora = datetime.now()
    hoy_inicio = ahora.replace(hour=0, minute=0, second=0, microsecond=0)
    
    # 1. Ingresos hoy
    total_hoy = session.exec(
        select(func.sum(Venta.total)).where(Venta.fecha >= hoy_inicio)
    ).one() or 0.0
    
    # 2. Órdenes hoy
    count_hoy = session.exec(
        select(func.count(Venta.id)).where(Venta.fecha >= hoy_inicio)
    ).one() or 0
    
    # 3. Stock bajo (Uniendo con Producto para obtener stock_minimo)
    count_bajo = session.exec(
        select(func.count(Inventario.id))
        .join(Producto, Inventario.id_producto == Producto.id)
        .where(Inventario.cantidad_actual <= Producto.stock_minimo)
    ).one() or 0
    
    # 4. Nuevos clientes (últimos 7 días)
    hace_semana = ahora - timedelta(days=7)
    count_clientes = session.exec(
        select(func.count(Cliente.id)).where(Cliente.fecha_registro >= hace_semana)
    ).one() or 0
    
    return {
        "ingresos_hoy": float(total_hoy),
        "ordenes_hoy": count_hoy,
        "stock_bajo": count_bajo,
        "nuevos_clientes_7d": count_clientes
    }


def get_alertas_recientes(session: Session, limit: int = 5) -> List[Dict[str, Any]]:
    """Obtiene las alertas de stock más recientes que están activas"""
    statement = (
        select(AlertaStock)
        .where(AlertaStock.estado == EstadoAlerta.ACTIVA)
        .order_by(desc(AlertaStock.fecha_creacion))
        .limit(limit)
    )
    results = session.exec(statement).all()
    return [
        {
            "id": a.id,
            "producto": a.producto.nombre if a.producto else "Producto Desconocido",
            "cantidad_actual": a.cantidad_actual,
            "stock_minimo": a.stock_minimo,
            "fecha": a.fecha_creacion.isoformat()
        } for a in results
    ]


def get_productos_destacados(session: Session) -> Dict[str, Any]:
    """Obtiene el producto estrella en cantidad e ingresos"""
    # Más vendido (Cantidad)
    mas_vendido_stmt = (
        select(Producto.nombre, func.sum(DetalleVenta.cantidad).label("total"))
        .join(DetalleVenta, DetalleVenta.id_producto == Producto.id)
        .group_by(Producto.id, Producto.nombre)
        .order_by(desc("total"))
        .limit(1)
    )
    mas_vendido = session.exec(mas_vendido_stmt).first()
    
    # Más rentable (Ingresos totales - simplificado si no hay costo variable por lote)
    mas_rentable_stmt = (
        select(Producto.nombre, func.sum(DetalleVenta.subtotal).label("total"))
        .join(DetalleVenta, DetalleVenta.id_producto == Producto.id)
        .group_by(Producto.id, Producto.nombre)
        .order_by(desc("total"))
        .limit(1)
    )
    mas_rentable = session.exec(mas_rentable_stmt).first()
    
    return {
        "mas_vendido": {"nombre": mas_vendido[0], "valor": mas_vendido[1]} if mas_vendido else None,
        "mas_rentable": {"nombre": mas_rentable[0], "valor": mas_rentable[1]} if mas_rentable else None
    }
