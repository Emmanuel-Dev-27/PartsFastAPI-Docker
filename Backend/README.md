# PartsFastAPI: Backend

El backend de **PartsFastAPI** es un API REST robusto y escalable diseñado para gestionar toda la lógica de negocio del sistema de autopartes.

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

### 4. Inicialización
Ejecuta el script para crear la base de datos y el usuario administrador inicial (`admin`/`admin`):
```bash
python -m app.initial_data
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
