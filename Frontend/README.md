# PartsFastAPI: Frontend

La interfaz de usuario de **PartsFastAPI** está diseñada para ser rápida, responsiva y fácil de usar, permitiendo a los empleados gestionar el inventario y las ventas de manera eficiente.

---

## Tecnologías Utilizadas

- **React 19**: Biblioteca principal para la construcción de interfaces.
- **TypeScript**: Para un desarrollo seguro y robusto.
- **Vite**: Herramienta de construcción y servidor de desarrollo ultrarrápido.
- **Pico.css**: Framework CSS minimalista y basado en clases semánticas.
- **Lucide React**: Set de iconos elegantes y consistentes.
- **Axios**: Cliente HTTP para las peticiones a la API.
- **React Router Dom**: Gestión de navegación y rutas.
- **Recharts**: Visualización de datos y estadísticas.

---

## Características Implementadas

- **Dashboard**: Vista general con estadísticas clave y alertas de stock.
- **Gestión de Usuarios**: Registro, login y administración de cuentas.
- **Catálogo de Productos**: Búsqueda avanzada con filtros por marca, categoría y vehículo.
- **Módulo de Ventas**: Interfaz para registrar transacciones y gestionar clientes.
- **Control de Inventario**: Historial de movimientos y ajustes de stock.
- **Proveedores**: Gestión de contactos y órdenes de compra.

---

## Instalación y Desarrollo

### Requisitos
- Node.js (versión 18 o superior)
- pnpm (recomendado) o npm

### Pasos
1. Instalar dependencias:
   ```bash
   pnpm install
   ```
2. Iniciar el servidor de desarrollo:
   ```bash
   pnpm dev
   ```
3. Construir para producción:
   ```bash
   pnpm build
   ```

---

## Estructura de Carpetas

```
Frontend/
├── src/
│   ├── api/          # Cliente Axios configurado
│   ├── components/   # Componentes reutilizables
│   ├── context/      # Contextos globales (Auth)
│   ├── pages/        # Vistas principales de la aplicación
│   ├── assets/       # Imágenes y recursos estáticos
│   └── App.tsx       # Configuración de rutas
├── public/           # Archivos públicos
└── index.html        # Plantilla principal
```

---

## Configuración de la API y Docker

### Cliente API
El frontend se comunica con el backend mediante un cliente Axios configurado en `src/api/client.ts`. 

### Soporte SPA (Docker)
Para el despliegue en Docker, se incluye un archivo `nginx.conf` que redirige todas las peticiones a `index.html`. Esto es esencial para que **React Router** funcione correctamente y no se produzcan errores 404 al recargar la página.

---

## Estilo Visual

Se utiliza **Pico.css** para asegurar un diseño limpio y moderno sin la sobrecarga de frameworks más pesados. La paleta de colores es profesional y está adaptada para largas jornadas de trabajo en entornos administrativos.
