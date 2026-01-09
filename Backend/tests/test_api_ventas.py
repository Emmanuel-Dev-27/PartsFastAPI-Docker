import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session
from app.db.models.catalogo import Producto, Marca, Categoria
from app.db.models.cliente import Cliente
from app.crud import crud_inventario

def test_crear_venta_integracion(client: TestClient, session: Session, auth_headers: dict):
    # Setup: Crear marca, producto, stock y cliente
    marca = Marca(nombre="Toyota")
    cat = Categoria(nombre="Repuestos")
    session.add(marca)
    session.add(cat)
    session.commit()
    
    producto = Producto(sku="P1", nombre="Filtro", precio_venta=10.0, codigo_fabricante="F-1", id_marca=marca.id, id_categoria=cat.id)
    session.add(producto)
    session.commit()
    
    # Agregar stock
    from app.db.models.inventario import MovimientoCreate, TipoMovimiento
    crud_inventario.registrar_movimiento(session, MovimientoCreate(
        id_producto=producto.id,
        tipo_movimiento=TipoMovimiento.ENTRADA,
        cantidad=10,
        motivo="Stock inicial"
    ))
    
    cliente = Cliente(nombre="Juan", email="juan@test.com", telefono="123", direccion="Calle 1")
    session.add(cliente)
    session.commit()
    
    # Action: Registrar venta vía API
    venta_data = {
        "id_cliente": cliente.id,
        "detalles": [
            {"id_producto": producto.id, "cantidad": 2}
        ]
    }
    
    response = client.post("/api/v1/ventas/", json=venta_data, headers=auth_headers)
    
    # Assert
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 20.0
    
    # Verificar stock descontado
    assert crud_inventario.get_stock_producto(session, producto.id) == 8

def test_rbac_acceso_denegado_reportes(client: TestClient, session: Session):
    # Setup: Usuario vendedor sin permisos de reporte (en el sistema real, pero aquí usaremos el fixture de admin y quitaremos el header si queremos probar falta de auth, o crearemos un vendedor)
    # Vamos a crear un usuario vendedor para probar RBAC
    from app.db.models.auth import User, UserRole
    from app.auth.security import create_access_token, get_password_hash
    
    vendedor = User(
        username="vendedor1",
        email="v@test.com",
        role=UserRole.VENDEDOR,
        hashed_password=get_password_hash("pass")
    )
    session.add(vendedor)
    session.commit()
    
    token = create_access_token(data={"sub": vendedor.username})
    headers = {"Authorization": f"Bearer {token}"}
    
    # Action: Intentar acceder a reportes
    response = client.get("/api/v1/reportes/financiero", headers=headers)
    
    # Assert
    assert response.status_code == 403
    assert response.json()["detail"] == "No tiene permisos suficientes para realizar esta acción"
