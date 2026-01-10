import random
from datetime import datetime, timedelta
from faker import Faker
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

# Configuración
# Cambia 'localhost', 'user', 'password' y 'autopartes' por tus credenciales
DB_URL = "postgresql://postgres:mncmencr@localhost:55001/autopartes"
engine = create_engine(DB_URL)
Session = sessionmaker(bind=engine)
session = Session()
fake = Faker(['es_ES']) # Datos en español

def populate():
    print("Iniciando carga de datos...")

    # 1. Usuarios
    roles = ['ADMIN', 'VENDEDOR', 'ALMACENISTA', 'GERENTE']
    user_ids = []
    for _ in range(10):
        username = fake.unique.user_name()
        res = session.execute(text(f"""
            INSERT INTO "user" (username, full_name, email, hashed_password, disabled, role)
            VALUES ('{username}', '{fake.name()}', '{fake.unique.email()}', 'secret_hash', false, '{random.choice(roles)}')
            RETURNING id
        """))
        user_ids.append(res.fetchone()[0])

    # 2. Marcas y Categorías
    marcas_autos = ['Toyota', 'Ford', 'Chevrolet', 'Nissan', 'Hyundai', 'BMW', 'Honda']
    marca_ids = []
    for m in marcas_autos:
        res = session.execute(text(f"INSERT INTO marca (nombre) VALUES ('{m}') RETURNING id"))
        marca_ids.append(res.fetchone()[0])

    categorias = ['Motor', 'Frenos', 'Suspensión', 'Eléctrico', 'Carrocería', 'Luces']
    cat_ids = []
    for c in categorias:
        res = session.execute(text(f"INSERT INTO categoria (nombre) VALUES ('{c}') RETURNING id"))
        cat_ids.append(res.fetchone()[0])

    # 3. Proveedores
    prov_ids = []
    for _ in range(20):
        res = session.execute(text(f"""
            INSERT INTO proveedor (nombre, razon_social, ruc_nit, telefono, email, direccion, contacto_principal, activo, fecha_registro)
            VALUES ('{fake.company()}', '{fake.company()} SA', '{fake.unique.numerify('##########')}', '{fake.phone_number()}', 
                    '{fake.company_email()}', '{fake.address()}', '{fake.name()}', true, now())
            RETURNING id
        """))
        prov_ids.append(res.fetchone()[0])

    # 4. Productos
    prod_ids = []
    for _ in range(100):
        res = session.execute(text(f"""
            INSERT INTO producto (sku, codigo_fabricante, nombre, es_universal, precio_venta, stock_minimo, id_marca, id_categoria)
            VALUES ('{fake.unique.bothify(text='??-####')}', '{fake.bothify(text='FAB-####')}', 
                    '{fake.word().capitalize()} de {random.choice(['Freno', 'Aceite', 'Motor', 'Aire'])}', 
                    {random.choice([True, False])}, {round(random.uniform(10, 500), 2)}, 5, 
                    {random.choice(marca_ids)}, {random.choice(cat_ids)})
            RETURNING id
        """))
        prod_ids.append(res.fetchone()[0])

    # 5. Inventario Inicial
    for p_id in prod_ids:
        session.execute(text(f"""
            INSERT INTO inventario (id_producto, cantidad_actual, ubicacion, ultima_actualizacion)
            VALUES ({p_id}, {random.randint(10, 100)}, 'Pasillo {random.randint(1, 10)}', now())
        """))

    session.commit()
    print(f"¡Éxito! Se han insertado {len(prod_ids)} productos con sus dependencias.")

populate()