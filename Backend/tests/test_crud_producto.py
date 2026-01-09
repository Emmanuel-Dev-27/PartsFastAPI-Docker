import pytest
from sqlmodel import Session
from app.crud import crud_producto
from app.db.models.catalogo import Producto, Marca, Categoria

def test_create_producto(session: Session):
    # Setup
    marca = Marca(nombre="Bosch")
    cat = Categoria(nombre="Frenos")
    session.add(marca)
    session.add(cat)
    session.commit()
    
    producto_in = {
        "sku": "PROD-001",
        "nombre": "Pastillas de Freno",
        "codigo_fabricante": "B-123",
        "id_marca": marca.id,
        "id_categoria": cat.id,
        "precio_venta": 45.0,
        "stock_minimo": 10
    }
    
    # Action
    producto = Producto(**producto_in)
    session.add(producto)
    session.commit()
    
    # Assert
    assert producto.id is not None
    assert producto.nombre == "Pastillas de Freno"
    assert producto.sku == "PROD-001"

def test_get_productos_paginados(session: Session):
    # Setup
    marca = Marca(nombre="Generic")
    cat = Categoria(nombre="General")
    session.add(marca)
    session.add(cat)
    session.commit()
    
    for i in range(5):
        p = Producto(
            sku=f"SKU-{i}",
            nombre=f"Producto {i}",
            codigo_fabricante=f"CODE-{i}",
            id_marca=marca.id,
            id_categoria=cat.id,
            precio_venta=10.0 * i
        )
        session.add(p)
    session.commit()
    
    # Action
    result = crud_producto.get_productos_paginados(session, limit=3)
    
    # Assert
    assert len(result["items"]) == 3
    assert result["total"] == 5
    assert result["items"][0].nombre == "Producto 0"
