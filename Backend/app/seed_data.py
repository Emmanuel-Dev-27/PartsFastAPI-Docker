import json
import logging
import os
from sqlmodel import Session, select
from app.db.session import engine
from app.db.models.catalogo import Producto, Marca, Categoria

# Configure Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BASE_JSON_PATH = os.path.join(os.path.dirname(__file__), 'db', 'base.json')

def load_data():
    if not os.path.exists(BASE_JSON_PATH):
        logger.error(f"File not found: {BASE_JSON_PATH}")
        return []
    with open(BASE_JSON_PATH, 'r', encoding='utf-8') as f:
        return json.load(f)

def get_or_create_marca(session: Session, nombre_marca: str) -> Marca:
    statement = select(Marca).where(Marca.nombre == nombre_marca)
    marca = session.exec(statement).first()
    if not marca:
        marca = Marca(nombre=nombre_marca)
        session.add(marca)
        session.commit()
        session.refresh(marca)
        logger.info(f"Created Brand: {nombre_marca}")
    return marca

def get_or_create_categoria(session: Session, nombre_categoria: str) -> Categoria:
    statement = select(Categoria).where(Categoria.nombre == nombre_categoria)
    categoria = session.exec(statement).first()
    if not categoria:
        categoria = Categoria(nombre=nombre_categoria)
        session.add(categoria)
        session.commit()
        session.refresh(categoria)
        logger.info(f"Created Category: {nombre_categoria}")
    return categoria

def seed_products():
    data = load_data()
    if not data:
        logger.warning("No data to seed.")
        return

    with Session(engine) as session:
        for item in data:
            # Check if product exists by SKU
            statement = select(Producto).where(Producto.sku == item['sku'])
            existing_product = session.exec(statement).first()

            if existing_product:
                logger.info(f"Skipping existing product: {item['sku']}")
                continue

            # Ensure Brand and Category exist
            marca = get_or_create_marca(session, item['marca'])
            categoria = get_or_create_categoria(session, item['categoria'])

            # Create Product
            nuevo_producto = Producto(
                sku=item['sku'],
                codigo_fabricante=item['codigo_fabricante'],
                nombre=item['nombre'],
                precio_venta=item['precio'],
                stock_minimo=item['stock_minimo'],
                id_marca=marca.id,
                id_categoria=categoria.id,
                es_universal=False # Default based on JSON structure
            )
            session.add(nuevo_producto)
            logger.info(f"Adding product: {item['nombre']}")
        
        session.commit()
        logger.info("Seeding completed successfully!")

if __name__ == "__main__":
    seed_products()
