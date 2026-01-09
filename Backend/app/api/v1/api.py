from fastapi import APIRouter

from app.api.v1.endpoints import auth, productos, ventas, inventario, proveedores, ordenes_compra, clientes, reportes, logs

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(auth.router)
api_router.include_router(productos.router)
api_router.include_router(ventas.router)
api_router.include_router(inventario.router)
api_router.include_router(proveedores.router)
api_router.include_router(ordenes_compra.router)
api_router.include_router(clientes.router)
api_router.include_router(reportes.router)
api_router.include_router(logs.router)
