from typing import Optional
from sqlmodel import Session, select
from fastapi import HTTPException

from app.db.models.proveedor import (
    Proveedor,
    ProveedorCreate,
    ProveedorUpdate,
    ProductoProveedor,
    ProductoProveedorCreate,
)
from app.db.models.catalogo import Producto


def create_proveedor(session: Session, proveedor_data: ProveedorCreate) -> Proveedor:
    """Crea un nuevo proveedor"""
    # Verificar que no exista un proveedor con el mismo RUC/NIT
    statement = select(Proveedor).where(Proveedor.ruc_nit == proveedor_data.ruc_nit)
    existing = session.exec(statement).first()
    if existing:
        raise HTTPException(status_code=400, detail="Ya existe un proveedor con ese RUC/NIT")
    
    # Verificar nombre único
    statement = select(Proveedor).where(Proveedor.nombre == proveedor_data.nombre)
    existing = session.exec(statement).first()
    if existing:
        raise HTTPException(status_code=400, detail="Ya existe un proveedor con ese nombre")
    
    proveedor = Proveedor(**proveedor_data.model_dump())
    session.add(proveedor)
    session.commit()
    session.refresh(proveedor)
    return proveedor


def get_proveedor(session: Session, id_proveedor: int) -> Proveedor:
    """Obtiene un proveedor por ID"""
    proveedor = session.get(Proveedor, id_proveedor)
    if not proveedor:
        raise HTTPException(status_code=404, detail="Proveedor no encontrado")
    return proveedor


def get_proveedores(
    session: Session,
    skip: int = 0,
    limit: int = 100,
    activos_only: bool = True
) -> list[Proveedor]:
    """Obtiene lista de proveedores (paginado)"""
    statement = select(Proveedor)
    
    if activos_only:
        statement = statement.where(Proveedor.activo == True)
    
    statement = statement.offset(skip).limit(limit).order_by(Proveedor.nombre)
    proveedores = session.exec(statement).all()
    return list(proveedores)


def update_proveedor(
    session: Session,
    id_proveedor: int,
    proveedor_data: ProveedorUpdate
) -> Proveedor:
    """Actualiza un proveedor"""
    proveedor = get_proveedor(session, id_proveedor)
    
    # Actualizar solo los campos proporcionados
    update_data = proveedor_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(proveedor, key, value)
    
    session.add(proveedor)
    session.commit()
    session.refresh(proveedor)
    return proveedor


def delete_proveedor(session: Session, id_proveedor: int) -> Proveedor:
    """Desactiva un proveedor (soft delete)"""
    proveedor = get_proveedor(session, id_proveedor)
    proveedor.activo = False
    session.add(proveedor)
    session.commit()
    session.refresh(proveedor)
    return proveedor


def asignar_producto_proveedor(
    session: Session,
    asignacion_data: ProductoProveedorCreate
) -> ProductoProveedor:
    """Asigna un producto a un proveedor con precio y tiempo de entrega"""
    # Verificar que el producto existe
    producto = session.get(Producto, asignacion_data.id_producto)
    if not producto:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    
    # Verificar que el proveedor existe
    proveedor = get_proveedor(session, asignacion_data.id_proveedor)
    
    # Verificar si ya existe la relación
    statement = select(ProductoProveedor).where(
        ProductoProveedor.id_producto == asignacion_data.id_producto,
        ProductoProveedor.id_proveedor == asignacion_data.id_proveedor
    )
    existing = session.exec(statement).first()
    
    if existing:
        # Actualizar la relación existente
        existing.precio_compra = asignacion_data.precio_compra
        existing.tiempo_entrega_dias = asignacion_data.tiempo_entrega_dias
        existing.es_proveedor_principal = asignacion_data.es_proveedor_principal
        session.add(existing)
        session.commit()
        session.refresh(existing)
        return existing
    
    # Si es proveedor principal, desmarcar otros
    if asignacion_data.es_proveedor_principal:
        statement = select(ProductoProveedor).where(
            ProductoProveedor.id_producto == asignacion_data.id_producto,
            ProductoProveedor.es_proveedor_principal == True
        )
        otros_principales = session.exec(statement).all()
        for otro in otros_principales:
            otro.es_proveedor_principal = False
            session.add(otro)
    
    # Crear nueva relación
    producto_proveedor = ProductoProveedor(**asignacion_data.model_dump())
    session.add(producto_proveedor)
    session.commit()
    session.refresh(producto_proveedor)
    return producto_proveedor


def get_productos_por_proveedor(session: Session, id_proveedor: int) -> list[dict]:
    """Obtiene todos los productos de un proveedor con sus precios"""
    proveedor = get_proveedor(session, id_proveedor)
    
    statement = (
        select(ProductoProveedor, Producto)
        .join(Producto, ProductoProveedor.id_producto == Producto.id)
        .where(ProductoProveedor.id_proveedor == id_proveedor)
        .order_by(Producto.nombre)
    )
    
    results = session.exec(statement).all()
    
    productos = []
    for pp, producto in results:
        productos.append({
            "id_producto": producto.id,
            "nombre": producto.nombre,
            "sku": producto.sku,
            "precio_compra": pp.precio_compra,
            "precio_venta": producto.precio_venta,
            "tiempo_entrega_dias": pp.tiempo_entrega_dias,
            "es_proveedor_principal": pp.es_proveedor_principal
        })
    
    return productos


def get_proveedores_por_producto(session: Session, id_producto: int) -> list[dict]:
    """Obtiene todos los proveedores de un producto"""
    producto = session.get(Producto, id_producto)
    if not producto:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    
    statement = (
        select(ProductoProveedor, Proveedor)
        .join(Proveedor, ProductoProveedor.id_proveedor == Proveedor.id)
        .where(ProductoProveedor.id_producto == id_producto)
        .where(Proveedor.activo == True)
        .order_by(ProductoProveedor.es_proveedor_principal.desc(), Proveedor.nombre)
    )
    
    results = session.exec(statement).all()
    
    proveedores = []
    for pp, proveedor in results:
        proveedores.append({
            "id_proveedor": proveedor.id,
            "nombre": proveedor.nombre,
            "precio_compra": pp.precio_compra,
            "tiempo_entrega_dias": pp.tiempo_entrega_dias,
            "es_proveedor_principal": pp.es_proveedor_principal,
            "contacto": proveedor.contacto_principal,
            "telefono": proveedor.telefono
        })
    
    return proveedores
