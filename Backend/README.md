# ⚙️ PartsFastAPI: High-Performance Backend (FastAPI + SQLModel)

El núcleo de **PartsFastAPI** es una API REST robusta y scalables diseñada bajo los principios de código limpio y arquitectura modular para la gestión integral de autopartes.

---

## 🛠️ Stack Tecnológico y Seguridad

- **Framework**: **FastAPI**, aprovechando la programación asíncrona para manejar alta concurrencia de forma eficiente.
- **ORM**: **SQLModel**, integrando lo mejor de SQLAlchemy y Pydantic para garantizar un tipado estricto de extremo a extremo.
- **Base de Datos**: **PostgreSQL** (Producción) con soporte para migraciones ágiles y consistencia de datos.
- **Seguridad de Grado Industrial**:
    - Autenticación robusta mediante **JWT** (JSON Web Tokens).
    - Hashing de credenciales con **Argon2**, cumpliendo con los estándares modernos de ciberseguridad.

---

## 🚀 Logros de Ingeniería (Highlights)

- **Diseño de Modelo Relacional Complejo**: Implementación de un esquema ERD optimizado que gestiona múltiples relaciones críticas entre Usuarios, Productos, Compatibilidad Vehicular e Inventario.
- **Automatización de Datos**: Desarrollo de scripts de población de datos sintéticos (`fake_data`) para agilizar los entornos de prueba y el desarrollo local.
- **Arquitectura Limpia**: Organización del código siguiendo una clara separación de responsabilidades (CRUD, API, Core, DB), lo que facilita el mantenimiento y la escalabilidad técnica.
- **Testing & Calidad**: Implementación de una suite de pruebas con **Pytest**, asegurando la integridad funcional de las rutas críticas del sistema.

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

## 🚦 API Endpoints

La documentación interactiva permite explorar y probar la API en tiempo real:
- **Swagger UI**: `http://localhost:8000/docs` — Dashboard interactivo para pruebas de endpoints.
- **ReDoc**: `http://localhost:8000/redoc` — Documentación estática detallada.

### Módulos Principales:
- **Auth**: Registro, login y flujos de seguridad JWT.
- **Productos**: Gestión avanzada de catálogo y compatibilidades.
- **Inventario**: Control de movimientos, ajustes y sistema de alertas automáticas.
- **Ventas**: Procesamiento de transacciones y consulta de historial.
- **Abastecimiento**: Control de proveedores y órdenes de compra.
- **Análisis**: Generación de estadísticas y reportes financieros.

---

## 📂 Estructura del Proyecto

El código está estructurado de forma modular para facilitar la escalabilidad:

```
Backend/
├── app/
│   ├── api/          # Controladores de rutas y endpoints
│   ├── auth/         # Lógica de seguridad y gestión de tokens
│   ├── core/         # Configuración global y constantes
│   ├── crud/         # Abstracción de operaciones de base de datos
│   ├── db/           # Definición de modelos SQLModel y sesión
│   └── main.py       # Punto de entrada de la aplicación FastAPI
├── tests/            # Tests unitarios y de integración (Pytest)
└── requirements.txt  # Gestión de dependencias
```

---

## Ejecución de Tests

```bash
pytest --cov=app tests/
```
