# PartsFastAPI: Sistema de Gestión de Autopartes

Bienvenido a **PartsFastAPI**, una solución integral para el control de inventario, ventas y proveedores diseñada especialmente para el sector de autopartes. Este proyecto combina la potencia de un backend moderno con un frontend ágil para ofrecer una experiencia de gestión profesional y escalable.

---

## Estructura del Proyecto

El repositorio está dividido en dos componentes principales:

### [Backend](file:///home/encr/Programacion/Portafolio/PartsFastAPI/Backend)
Desarrollado con **FastAPI** y **SQLModel**, se encarga de la lógica de negocio, persistencia de datos y seguridad.
- **Tecnologías**: Python 3.10+, FastAPI, SQLModel (Alchemy/Pydantic), PostgreSQL, JWT, Argon2.
- [Ver documentación detallada del Backend](file:///home/encr/Programacion/Portafolio/PartsFastAPI/Backend/README.md)

### [Frontend](file:///home/encr/Programacion/Portafolio/PartsFastAPI/Frontend)
Una interfaz de usuario moderna construida con **React** y **Vite**.
- **Tecnologías**: React 19, TypeScript, Pico.css, Lucide React, Axios.
- [Ver documentación detallada del Frontend](file:///home/encr/Programacion/Portafolio/PartsFastAPI/Frontend/README.md)

---

## Arquitectura del Sistema

El sistema utiliza una arquitectura de cliente-servidor desacoplada:

```mermaid
graph LR
    A[Frontend: React + Vite] -- HTTP/JSON (JWT) --> B[Backend: FastAPI]
    B -- SQLModel --> C[(Base de Datos: PostgreSQL)]
```

1.  **Seguridad**: El acceso a los recursos está protegido mediante tokens JWT.
2.  **Validación**: Los datos son validados tanto en el cliente como en el servidor.
3.  **Trazabilidad**: Todas las acciones críticas se registran en logs de auditoría.

---

## Instalación y Configuración Rápida

Para poner en marcha el proyecto completo, sigue estos pasos:

### 1. Requisitos Previos
- Python 3.10+
- Node.js & npm/pnpm
- PostgreSQL (o SQLite para pruebas locales)

### 2. Configuración del Backend
```bash
cd Backend
python -m venv .venv
source .venv/bin/activate  # .venv\Scripts\activate en Windows
pip install -r requirements.txt
cp .env.example .env
# Configura tus variables en .env
python -m app.initial_data  # Crea usuario admin/admin (automático en Docker)
fastapi dev main.py
```

### 3. Configuración del Frontend
```bash
cd Frontend
pnpm install  # o npm install
pnpm dev
```

### 4. Construcción y Ejecución con Docker (Recomendado)
Para construir las imágenes e iniciar todos los servicios por primera vez:

```bash
docker compose up -d --build
```

El sistema estará accesible en:
- **Frontend**: `http://localhost` (Puerto 80)
- **Backend API**: `http://localhost:8000/api/v1`
- **Documentación API**: `http://localhost:8000/docs`

### 5. Ejecución Posterior
Si ya has construido las imágenes y solo deseas iniciar el sistema:
```bash
docker compose up -d
```

### 6. Actualización de Cambios en Docker
Si realizas cambios en el código y deseas que se reflejen en los contenedores:
```bash
docker compose up -d --build
```
Esto reconstruirá las imágenes necesarias y reiniciará los servicios con el código actualizado.

---

## 7. Requerimientos de Producción (Recomendado)
Para asegurar la estabilidad del sistema en un entorno de uso real:
- **Docker & Docker Compose**: Versiones actualizadas instaladas.
- **Memoria RAM**: Al menos 2GB recomendados para el conjunto de contenedores.
- **Espacio en Disco**: Garantizar al menos 5GB libres para la base de datos y logs.
- **Seguridad**: Se recomienda cambiar la `SECRET_KEY` en el archivo `docker-compose.yml` para el backend.

### 8. Mantenimiento y Respaldos
La integridad de tus datos es lo más importante. Sigue estas recomendaciones:

#### Realizar un Respaldo (Backup)
Hemos incluido un script en el backend para facilitar los backups manuales:
```bash
bash ./Backend/scripts/backup_db.sh
```
Esto generará un archivo `.sql` en la carpeta `./backups` en la raíz del backend.

#### Monitoreo de Salud
El sistema Docker ahora monitorea automáticamente si la base de datos está lista. Puedes ver el estado con:
```bash
docker compose ps
```
El servicio `db` debe mostrar "(healthy)".

---

## Características Principales

- **Gestión de Inventario**: Control de stock con alertas automáticas.
- **Catálogo Detallado**: Compatibilidad de vehículos y productos universales.
- **Ciclo de Compras**: Órdenes de compra y gestión de proveedores.
- **Punto de Venta**: Registro de ventas y fidelización de clientes.
- **Reportería**: Análisis financiero y de rotación de inventario.

---

## Créditos y Licencia

Este proyecto fue desarrollado como parte del curso de Análisis y Diseño de Sistemas.

- Licencia: MIT
