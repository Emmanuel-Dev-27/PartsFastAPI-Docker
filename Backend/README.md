# AUTO CARE MARGARITA: Backend

El backend de **AUTO CARE MARGARITA** es un API REST robusto y escalable diseñado para gestionar toda la lógica de negocio del sistema de autopartes.

---

## Características Técnicas

- **Autenticación**: Sistema JWT con hashing Argon2 para máxima seguridad.
- **Gestión de Catálogo**: Soporte para SKUs, códigos de fabricante y compatibilidad vehicular.
- **Inventario**: Control de stock en tiempo real con disparadores de alertas.
- **Ventas y Compras**: Procesamiento de transacciones con actualización automática de existencias.
- **Auditoría**: Registro detallado de acciones críticas para seguridad y control.

---

## Tecnologías

- **Framework**: [FastAPI](https://fastapi.tiangolo.com/)
- **ORM**: [SQLModel](https://sqlmodel.tiangolo.com/) (SQLAlchemy + Pydantic)
- **Base de Datos**: PostgreSQL (Soporta SQLite para desarrollo)
- **Seguridad**: PyJWT y Argon2
- **Testing**: Pytest con cobertura de código

---

## Modelo de Datos (ERD)

A continuación se presenta el diagrama de entidad-relación que describe la estructura de la base de datos y cómo interactúan los diferentes módulos:

```mermaid
erDiagram
    USER ||--o{ LOG_ACTIVIDAD : genera
    USER ||--o{ MOVIMIENTO_INVENTARIO : registra
    USER ||--o{ VENTA : procesa
    USER ||--o{ ORDEN_COMPRA : crea

    MARCA ||--o{ PRODUCTO : pertenece
    CATEGORIA ||--o{ PRODUCTO : pertenece
    
    PRODUCTO ||--o{ COMPATIBILIDAD : tiene
    VEHICULO ||--o{ COMPATIBILIDAD : admite
    
    PRODUCTO ||--o| INVENTARIO : tiene
    PRODUCTO ||--o{ MOVIMIENTO_INVENTARIO : registra
    PRODUCTO ||--o{ ALERTA_STOCK : genera
    
    INVENTARIO ||--o{ MOVIMIENTO_INVENTARIO : contiene

    PROVEEDOR ||--o{ PRODUCTO_PROVEEDOR : suministra
    PRODUCTO ||--o{ PRODUCTO_PROVEEDOR : es_suministrado_por
    
    PROVEEDOR ||--o{ ORDEN_COMPRA : recibe
    ORDEN_COMPRA ||--o{ DETALLE_ORDEN_COMPRA : contiene
    PRODUCTO ||--o{ DETALLE_ORDEN_COMPRA : incluido_en

    CLIENTE ||--o{ VENTA : realiza
    VENTA ||--o{ DETALLE_VENTA : contiene
    PRODUCTO ||--o{ DETALLE_VENTA : incluido_en

    USER {
        int id PK
        string username
        string email
        string hashed_password
        string full_name
        string role
        bool disabled
    }

    PRODUCTO {
        int id PK
        string sku
        string codigo_fabricante
        string nombre
        float precio_venta
        int stock_minimo
        int id_marca FK
        int id_categoria FK
    }

    INVENTARIO {
        int id PK
        int id_producto FK
        int cantidad_actual
        string ubicacion
        datetime ultima_actualizacion
    }

    VENTA {
        int id PK
        int id_cliente FK
        int id_usuario FK
        datetime fecha
        float total
    }

    PROVEEDOR {
        int id PK
        string nombre
        string ruc_nit
        string email
        bool activo
    }
```

---

## Instalación y Configuración

### 1. Entorno Virtual
```bash
python -m venv .venv
source .venv/bin/activate  # En Linux/Mac
# o
.venv\Scripts\activate  # En Windows
```

### 2. Dependencias
```bash
pip install -r requirements.txt
```

### 3. Variables de Entorno
Copia el archivo de ejemplo y configura tus credenciales:
```bash
cp .env.example .env
```

python -m app.initial_data
```

### 5. Generación de Datos de Prueba (Opcional)
Si deseas poblar el sistema con datos de prueba (marcas, productos, proveedores, etc.):

#### En Docker (Recomendado)
```bash
docker exec -it backend_autopartes python -m app.fake_data
```

#### Localmente (Sin Docker)
Asegúrate de tener configurado `DATABASE_URL` en tu archivo `.env` apuntando a tu instancia de PostgreSQL local y ejecuta:
```bash
python -m app.fake_data
```

---

## API Endpoints

La documentación interactiva está disponible una vez iniciado el servidor:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

### Módulos Principales:
- `/auth`: Registro, login y gestión de usuarios.
- `/productos`: CRUD de catálogo y compatibilidades.
- `/inventario`: Movimientos, ajustes y alertas.
- `/ventas`: Registro y consulta de transacciones.
- `/proveedores` & `/ordenes-compra`: Gestión de abastecimiento.
- `/reportes`: Estadísticas y análisis financiero.

---

## Estructura del Código

```
Backend/
├── app/
│   ├── api/          # Rutas y controladores del API
│   ├── auth/         # Lógica de seguridad y JWT
│   ├── core/         # Configuración global
│   ├── crud/         # Operaciones de base de datos
│   ├── db/           # Modelos SQLModel y sesión
│   └── main.py       # Punto de entrada FastAPI
├── tests/            # Tests unitarios e integración
└── requirements.txt  # Dependencias del proyecto
```

---

## Ejecución de Tests

```bash
pytest --cov=app tests/
```
