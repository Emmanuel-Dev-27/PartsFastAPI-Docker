import pytest
from sqlmodel import Session
from app.crud import crud_inventario, crud_producto
from app.db.models.catalogo import Producto, Marca, Categoria
from app.db.models.inventario import MovimientoCreate, TipoMovimiento
from app.core.exceptions import StockInsuficienteError

def test_registrar_movimiento_entrada(session: Session):
    # Setup
    marca = Marca(nombre="Test")
    cat = Categoria(nombre="Test Cat")
    session.add(marca)
    session.add(cat)
    session.commit()
    producto = Producto(sku="TEST-SKU", nombre="Test Prod", codigo_fabricante="FAB-1", id_marca=marca.id, id_categoria=cat.id, precio_venta=100.0)
    session.add(producto)
    session.commit()
    
    mov_in = MovimientoCreate(
        id_producto=producto.id,
        tipo_movimiento=TipoMovimiento.ENTRADA,
        cantidad=10,
        motivo="Test entrada"
    )
    
    # Action
    movimiento = crud_inventario.registrar_movimiento(session, mov_in)
    
    # Assert
    assert movimiento.cantidad_nueva == 10
    assert crud_inventario.get_stock_producto(session, producto.id) == 10

def test_registrar_movimiento_salida_insuficiente(session: Session):
    # Setup
    marca = Marca(nombre="Test")
    cat = Categoria(nombre="Test Cat")
    session.add(marca)
    session.add(cat)
    session.commit()
    producto = Producto(sku="TEST-SKU-2", nombre="Test Prod 2", codigo_fabricante="FAB-2", id_marca=marca.id, id_categoria=cat.id, precio_venta=100.0)
    session.add(producto)
    session.commit()
    
    mov_in = MovimientoCreate(
        id_producto=producto.id,
        tipo_movimiento=TipoMovimiento.SALIDA,
        cantidad=5,
        motivo="Test salida fail"
    )
    
    # Action & Assert
    with pytest.raises(StockInsuficienteError):
        crud_inventario.registrar_movimiento(session, mov_in)
