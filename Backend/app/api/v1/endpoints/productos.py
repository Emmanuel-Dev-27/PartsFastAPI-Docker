import os
import uuid
import shutil
from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Depends, Query, HTTPException, File, UploadFile
from sqlmodel import Session

from app.db.session import get_session
from app.crud import crud_producto
from app.db.models.catalogo import (
    Producto, ProductoUpdate, ProductoCreate, MarcaCreate, CategoriaCreate, Marca, Categoria
)
from app.auth.security import RoleChecker
from app.db.models.auth import User, UserRole

router = APIRouter(prefix="/productos", tags=["productos"])

UPLOAD_DIR = "static/uploads"

@router.post("/upload-image")
async def upload_image(
    file: UploadFile = File(...),
    current_user: User = Depends(RoleChecker([UserRole.ADMIN, UserRole.GERENTE]))
):
    """Sube una imagen de producto (máx 2MB)"""
    # 1. Validar tamaño (2MB = 2 * 1024 * 1024 bytes)
    file_size = 0
    file.file.seek(0, os.SEEK_END)
    file_size = file.file.tell()
    file.file.seek(0)
    
    if file_size > 2 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="El archivo no debe exceder los 2MB")

    # 2. Validar extensión
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in [".jpg", ".jpeg", ".png", ".webp"]:
        raise HTTPException(status_code=400, detail="Formato de imagen no soportado (jpg, png, webp)")

    # 3. Guardar con nombre único
    filename = f"{uuid.uuid4()}{ext}"
    file_path = os.path.join(UPLOAD_DIR, filename)
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return {"url": f"/static/uploads/{filename}"}


@router.get("/")
async def listar_productos(
    q: Optional[str] = Query(None, description="Búsqueda por nombre, SKU, marca o código"),
    id_vehiculo: Optional[int] = Query(None, description="Filtrar por vehículo compatible"),
    id_marca: Optional[int] = Query(None, description="Filtrar por marca"),
    id_categoria: Optional[int] = Query(None, description="Filtrar por categoría"),
    ordenar_por: str = Query("nombre", enum=["nombre", "precio", "stock"]),
    sentido: str = Query("asc", enum=["asc", "desc"]),
    offset: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    session: Session = Depends(get_session)
):
    """
    Lista productos con búsqueda avanzada, filtros, ordenamiento y paginación.
    """
    return crud_producto.get_productos_paginados(
        session, q, id_vehiculo, id_marca, id_categoria, ordenar_por, sentido, offset, limit
    )


@router.get("/marcas")
async def obtener_marcas(session: Session = Depends(get_session)):
    """Lista todas las marcas disponibles"""
    return crud_producto.get_marcas(session)


@router.get("/categorias")
async def obtener_categorias(session: Session = Depends(get_session)):
    """Lista todas las categorías disponibles"""
    return crud_producto.get_categorias(session)


@router.put("/{id}", response_model=Producto)
async def actualizar_producto(
    id: int,
    producto_in: ProductoUpdate,
    session: Session = Depends(get_session)
):
    """Actualiza un producto existente"""
    producto = crud_producto.get_producto(session=session, producto_id=id)
    if not producto:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    
    producto_actualizado = crud_producto.update_producto(
        session=session, db_producto=producto, producto_in=producto_in
    )
    return producto_actualizado


@router.post("/", response_model=Producto)
async def crear_producto(
    producto_in: ProductoCreate,
    session: Session = Depends(get_session),
    current_user: User = Depends(RoleChecker([UserRole.ADMIN, UserRole.GERENTE]))
):
    """Crea un nuevo producto (ADMIN/GERENTE)"""
    return crud_producto.create_producto(session, producto_in)


@router.post("/marcas", response_model=Marca)
async def crear_marca(
    marca_in: MarcaCreate,
    session: Session = Depends(get_session),
    current_user: User = Depends(RoleChecker([UserRole.ADMIN, UserRole.GERENTE]))
):
    """Crea una nueva marca (ADMIN/GERENTE)"""
    return crud_producto.create_marca(session, marca_in)


@router.post("/categorias", response_model=Categoria)
async def crear_categoria(
    categoria_in: CategoriaCreate,
    session: Session = Depends(get_session),
    current_user: User = Depends(RoleChecker([UserRole.ADMIN, UserRole.GERENTE]))
):
    """Crea una nueva categoría (ADMIN/GERENTE)"""
    return crud_producto.create_categoria(session, categoria_in)

