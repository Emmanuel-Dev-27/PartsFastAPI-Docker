# 🚗 Sistema de Gestión de Autopartes

Sistema backend completo para la gestión de inventario, ventas y proveedores de autopartes, desarrollado con **FastAPI** y **SQLModel**.

## 📋 Tabla de Contenidos

- [Características](#-características)
- [Tecnologías](#-tecnologías)
- [Estructura del Proyecto](#-estructura-del-proyecto)
- [Instalación](#-instalación)
- [Configuración](#-configuración)
- [Uso](#-uso)
- [API Endpoints](#-api-endpoints)
- [Modelos de Datos](#-modelos-de-datos)
- [Autenticación](#-autenticación)

## ✨ Características

### 🔐 Autenticación y Seguridad
- Sistema de registro y login de usuarios
- Autenticación JWT (JSON Web Tokens)
- Hash de contraseñas con Argon2
- Protección de endpoints sensibles

### 📦 Gestión de Catálogo
- **Productos**: SKU, código fabricante, precios, stock mínimo
- **Marcas y Categorías**: Organización de productos
- **Compatibilidad de Vehículos**: Sistema para vincular productos con vehículos específicos
- **Productos Universales**: Soporte para productos compatibles con múltiples vehículos

### 📊 Sistema de Inventario
- **Control de Stock**: Seguimiento en tiempo real del inventario
- **Movimientos de Inventario**: Registro completo de entradas, salidas, ajustes y devoluciones
- **Historial Completo**: Trazabilidad de todos los cambios en el inventario
- **Alertas Automáticas**: Notificaciones cuando el stock está por debajo del mínimo
- **Ubicaciones**: Gestión de ubicaciones en almacén

### 🏢 Gestión de Proveedores
- **CRUD de Proveedores**: Información completa (RUC/NIT, contacto, dirección)
- **Productos por Proveedor**: Asignación de productos con precios de compra
- **Proveedor Principal**: Identificación del proveedor preferido por producto
- **Tiempo de Entrega**: Control de plazos de entrega por proveedor

### 🛒 Órdenes de Compra
- **Creación de Órdenes**: Generación automática de números de orden
- **Estados**: PENDIENTE, CONFIRMADA, RECIBIDA, CANCELADA
- **Detalles de Orden**: Múltiples productos por orden
- **Recepción Automática**: Actualización automática del inventario al recibir mercancía
- **Seguimiento**: Historial completo de órdenes por proveedor

###  Gestión de Ventas
- **Registro de Ventas**: Proceso completo de venta con vinculación a cliente y vendedor
- **Descuento Automático**: Reducción de stock inmediata### 11. Pruebas Automatizadas ✅
- **Tests Unitarios**: Validación de lógica CRUD y reglas de negocio.
- **Tests de Integración**: Flujos completos de API (Ventas -> Inventario -> Auditoría).
- **Cobertura**: Cobertura actual del ~68% de la base de código.

Se ha completado satisfactoriamente toda la infraestructura requerida para el backend robusto.
- **Fidelización**: Seguimiento de puntos acumulados
- **Historial de Compras**: Consulta rápida de compras previas por cliente

## 🛠 Tecnologías

- **Framework**: [FastAPI](https://fastapi.tiangolo.com/) - Framework web moderno y rápido
- **ORM**: [SQLModel](https://sqlmodel.tiangolo.com/) - ORM basado en Pydantic y SQLAlchemy
- **Base de Datos**: SQLite (desarrollo) / PostgreSQL (producción recomendada)
- **Autenticación**: JWT con PyJWT
- **Hashing**: Argon2 para contraseñas
- **Validación**: Pydantic para validación de datos
- **Documentación**: Swagger UI y ReDoc automáticos

## 📁 Estructura del Proyecto

```
Backend/
├── app/
│ ├── api/
│ │ └── v1/
│ │   ├── api.py                 # Router principal
│ │   └── endpoints/
│ │       ├── auth.py            # Autenticación
│ │       ├── productos.py       # Gestión de productos
│ │       ├── ventas.py          # Gestión de ventas
│ │       ├── inventario.py      # Gestión de inventario
│ │       ├── proveedores.py     # Gestión de proveedores
│ │       └── ordenes_compra.py  # Órdenes de compra
│ ├── auth/
│ │ └── security.py                # Funciones de seguridad y JWT
│ ├── core/
│ │ └── config.py                  # Configuración de la aplicación
│ ├── crud/
│ │ ├── crud_producto.py           # Operaciones CRUD de productos
│ │ ├── crud_venta.py              # Operaciones CRUD de ventas
│ │ ├── crud_inventario.py         # Operaciones CRUD de inventario
│ │ ├── crud_proveedor.py          # Operaciones CRUD de proveedores
│ │ └── crud_orden_compra.py       # Operaciones CRUD de órdenes
│ ├── db/
│ │ ├── models/
│ │ │ ├── __init__.py            # Importaciones de modelos
│ │ │ ├── auth.py                # Modelos de usuarios
│ │ │ ├── catalogo.py            # Modelos de catálogo
│ │ │ ├── inventario.py          # Modelos de inventario
│ │ │ └── proveedor.py           # Modelos de proveedores
│ │ └── session.py                 # Configuración de base de datos
│ ├── initial_data.py              # Script de inicialización de datos
│ └── main.py                        # Aplicación principal
├── tests/                             # Tests
├── .env.example                       # Ejemplo de variables de entorno
├── main.py                            # Punto de entrada
└── requirements.txt                   # Dependencias
```

## 🚀 Instalación

### Prerrequisitos

- Python 3.10 o superior
- pip (gestor de paquetes de Python)

### Pasos

1. **Clonar el repositorio**
   ```bash
   git clone <url-del-repositorio>
   cd Analisis-y-dise-o-de-sistemas/Backend
   ```

2. **Crear entorno virtual**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # En Linux/Mac
   # o
   .venv\Scripts\activate  # En Windows
   ```

3. **Instalar dependencias**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configurar variables de entorno**
   ```bash
   cp .env.example .env
   # Editar .env con tus configuraciones (SECRET_KEY, DATABASE_URL, etc.)
   ```

5. **Inicializar datos (Crear Superusuario)**
   
   Ejecutar el script de inicialización para crear el usuario administrador por defecto si no existe.
   ```bash
   python -m app.initial_data
   ```
   Esto creará el usuario:
   - **Username**: `admin`
   - **Password**: `admin`


## ⚙️ Configuración

El sistema utiliza un archivo `.env` para gestionar variables críticas. Se incluye un archivo `.env.example` como plantilla.

```env
# Base de datos
DATABASE_URL=sqlite:///./data.db

# Seguridad (JWT)
SECRET_KEY=tu-clave-secreta-super-segura-aqui
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

# Aplicación
PROJECT_NAME="Backend Autopartes"
```

## 💻 Uso

### Iniciar el servidor de desarrollo

```bash
fastapi dev main.py
```

El servidor estará disponible en: `http://localhost:8000`

### Documentación interactiva

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

### Crear primer usuario

```bash
# Usando la API desde Swagger UI o con curl:
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "email": "admin@example.com",
    "password": "admin123",
    "full_name": "Administrador"
  }'
```

### Obtener token de autenticación

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=admin123"
```

## 📡 API Endpoints

### Autenticación (`/api/v1/auth`)

| Método | Endpoint | Descripción | Auth | Rol |
|--------|----------|-------------|------|-----|
| POST | `/register` | Registrar nuevo usuario | No | - |
| POST | `/login` | Iniciar sesión (token) | No | - |
| GET | `/users` | Listar todos los usuarios | No | - |

### Clientes (`/api/v1/clientes`)

| Método | Endpoint | Descripción | Auth | Rol |
|--------|----------|-------------|------|-----|
| GET | `/` | Listar clientes | No | - |
| POST | `/` | Crear cliente | Sí | - |
| GET | `/{id}` | Obtener cliente | No | - |
| PUT | `/{id}` | Actualizar cliente | Sí | Adm, Ger, Ven |
| GET | `/{id}/historial` | Historial de compras | No | - |

### Ventas (`/api/v1/ventas`)

| Método | Endpoint | Descripción | Auth | Rol |
|--------|----------|-------------|------|-----|
| GET | `/` | Listar ventas | Sí | - |
| POST | `/` | Registrar venta | Sí | Adm, Ger, Ven |
| GET | `/{id}` | Obtener venta | Sí | - |

### Productos (`/api/v1/productos`)

| Método | Endpoint | Descripción | Auth | Rol |
|--------|----------|-------------|------|-----|
| GET | `/` | Listar productos (con filtros) | No | - |
| GET | `/marcas` | Listar todas las marcas | No | - |
| GET | `/categorias`| Listar todas las categorías | No | - |
| POST | `/` | Crear producto | Sí | Adm, Ger |
| GET | `/{id}` | Obtener producto | No | - |
| PUT | `/{id}` | Actualizar producto | Sí | Adm, Ger |

**Parámetros de búsqueda (`GET /`):**
- `q`: Búsqueda por texto (nombre, SKU, código, marca).
- `id_vehiculo`: Filtrar por compatibilidad con vehículo.
- `id_marca` / `id_categoria`: Filtros por taxonomía.
- `ordenar_por`: `nombre`, `precio`, `stock`.
- `sentido`: `asc`, `desc`.
- `limit` / `offset`: Paginación.

### Inventario (`/api/v1/inventario`)

| Método | Endpoint | Descripción | Auth | Rol |
|--------|----------|-------------|------|-----|
| GET | `/stock/{id_producto}` | Consultar stock | No | - |
| POST | `/movimiento` | Registrar movimiento | Sí | Adm, Ger, Alm |
| POST | `/ajuste` | Ajuste manual | Sí | Adm, Ger |
| POST | `/alertas/{id}/resolver`| Resolver alerta | Sí | Adm, Ger, Alm |

### Proveedores (`/api/v1/proveedores`)

| Método | Endpoint | Descripción | Auth | Rol |
|--------|----------|-------------|------|-----|
| GET | `/` | Listar proveedores | No | - |
| POST | `/` | Crear proveedor | Sí | Adm, Ger |
| PUT | `/{id}` | Actualizar proveedor | Sí | Adm, Ger |
| POST | `/{id}/productos` | Asignar producto | Sí | Adm, Ger |

### Órdenes de Compra (`/api/v1/ordenes-compra`)

| Método | Endpoint | Descripción | Auth | Rol |
|--------|----------|-------------|------|-----|
| POST | `/` | Crear orden | Sí | Adm, Ger |
| GET | `/` | Listar órdenes | Sí | Adm, Ger, Alm |
| POST | `/{id}/recepcion` | Registrar recepción | Sí | Adm, Ger, Alm |

### Reportes (`/api/v1/reportes`)

| Método | Endpoint | Descripción | Auth | Rol |
|--------|----------|-------------|------|-----|
| GET | `/ventas` | Ventas diarias/sem/men | Sí | Adm, Ger |
| GET | `/productos-top` | Top 10 más vendidos | Sí | Adm, Ger |
| GET | `/inventario-analisis`| Análisis de rotación | Sí | Adm, Ger |
| GET | `/financiero` | Resumen financiero | Sí | Adm, Ger |
| GET | `/inventario-resumen`| Movimientos por tipo | Sí | Adm, Ger |
| GET | `/proveedores-desempeño`| Desempeño proveedores| Sí | Adm, Ger |
| GET | `/productos-compras-top`| Top productos OC | Sí | Adm, Ger |

### Auditoría (`/api/v1/logs`)

| Método | Endpoint | Descripción | Auth | Rol |
|--------|----------|-------------|------|-----|
| GET | `/` | Consultar logs de actividad | Sí | Adm |

### Roles y Permisos

| Rol | Descripción | Permisos Clave |
|-----|-------------|----------------|
| **ADMIN** | Administrador total | Acceso a todo el sistema y gestión de usuarios |
| **GERENTE** | Gestión administrativa | CRUD proveedores, compras, inventario y clientes |
| **ALMACENISTA** | Control físico | Movimientos, resolución de alertas y recepción de OC |
| **VENDEDOR** | Operación comercial | Registro de ventas, consulta de stock y clientes |

## 🗄️ Modelos de Datos

### Catálogo

- **Producto**: Información del producto (SKU, nombre, precio, stock mínimo)
- **Marca**: Marcas de productos
- **Categoria**: Categorías de productos
- **Vehiculo**: Información de vehículos compatibles
- **Compatibilidad**: Relación producto-vehículo

### Inventario

- **Inventario**: Stock actual por producto
- **MovimientoInventario**: Historial de cambios (ENTRADA, SALIDA, AJUSTE, DEVOLUCION)
- **AlertaStock**: Alertas automáticas de stock bajo

### Proveedores

- **Proveedor**: Información del proveedor
- **ProductoProveedor**: Relación producto-proveedor con precios
- **OrdenCompra**: Órdenes de compra
- **DetalleOrdenCompra**: Items de cada orden

### Autenticación y Usuarios

- **User**: Usuarios con roles asignados (`ADMIN`, `VENDEDOR`, `ALMACENISTA`, `GERENTE`)

### Ventas y Clientes

- **Cliente**: Información del cliente y puntos de fidelidad
- **Venta**: Registro de transacción, total, cliente y vendedor
- **DetalleVenta**: Items específicos de la venta con precios históricos
### Auditoría y Notificaciones

- **LogActividad**: Registro maestro de todas las acciones críticas para auditoría.

### Manejo de Errores Estandarizado

El sistema devuelve errores en un formato JSON consistente:
```json
{
  "error": "TIPO_ERROR",
  "message": "Descripción amigable",
  "details": { ... }
}
```

## 🔐 Autenticación

El sistema utiliza JWT (JSON Web Tokens) para autenticación:

1. **Registro**: Crear cuenta con username, email y password
2. **Login**: Obtener token JWT
3. **Uso**: Incluir token en header `Authorization: Bearer <token>`

### Ejemplo de uso con token

```bash
# Obtener token
TOKEN=$(curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=admin123" | jq -r '.access_token')

# Usar token en request
curl -X POST "http://localhost:8000/api/v1/inventario/movimiento" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "id_producto": 1,
    "tipo_movimiento": "ENTRADA",
    "cantidad": 10,
    "motivo": "Compra inicial"
  }'
```

## 🧪 Testing

```bash
# Ejecutar tests
pytest

# Con cobertura
pytest --cov=app tests/
```

## 📝 Flujo de Trabajo Típico

### 1. Configurar Catálogo
1. Crear marcas y categorías
2. Crear productos
3. Definir compatibilidades con vehículos

### 2. Configurar Proveedores
1. Registrar proveedores
2. Asignar productos a proveedores con precios

### 3. Gestionar Inventario
1. Crear orden de compra
2. Recibir orden (actualiza inventario automáticamente)
3. El sistema genera alertas si el stock baja del mínimo

### 4. Realizar Ventas
1. Registrar venta
2. El inventario se actualiza automáticamente

## 🤝 Contribución

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 🧪 Pruebas Automatizadas

El sistema cuenta con una suite de pruebas unitarias y de integración utilizando `pytest`.

### Ejecución de Pruebas

Para ejecutar las pruebas:
```bash
# Dentro del directorio Backend/
pytest
```

Para ver la cobertura de código:
```bash
pytest --cov=app tests/
```

### Tecnologías de Testing
- **Pytest**: Framework principal.
- **SQLite (test.db)**: Base de datos aislada para pruebas.
- **FastAPI TestClient**: Para pruebas de integración de endpoints.

## 📄 Licencia

Este proyecto es parte de un trabajo universitario para el curso de Análisis y Diseño de Sistemas.

## 👥 Autores

- Emmanuel Cedeño - Proyecto Universidad

## 🙏 Agradecimientos

- FastAPI por el excelente framework
- SQLModel por simplificar el trabajo con bases de datos
- La comunidad de Python por las herramientas increíbles
