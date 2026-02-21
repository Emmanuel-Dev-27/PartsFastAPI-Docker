# 💻 PartsFastAPI: Client Interface (React + TypeScript)

Esta es la interfaz de usuario de **PartsFastAPI**, diseñada como una Single Page Application (SPA) de alto rendimiento para la gestión administrativa de autopartes.

---

## ⚡ Tecnologías y Herramientas

- **Core**: **React 19** para una gestión de estado eficiente y **TypeScript** para un desarrollo robusto con tipado estricto.
- **Build Tool**: **Vite**, optimizando los tiempos de compilación y recarga (HMR).
- **UI/UX**: **Pico.css** para un diseño minimalista y centrado en la semántica, junto con **Lucide React** para una iconografía consistente.
- **Data Handling**: **Axios** para el consumo de API y **Recharts** para el análisis visual de estadísticas y métricas.
- **Navigation**: **React Router Dom** para la gestión de rutas complejas y navegación fluida.

---

## 🛠️ Despliegue y Arquitectura Frontend

### Soporte SPA en Docker (Nginx)
Para garantizar una experiencia de usuario fluida, se implementó una configuración específica en **Nginx** (`nginx.conf`). Esto permite que **React Router** gestione las rutas internas, redirigiendo las peticiones al `index.html` y evitando errores 404 al refrescar el navegador en entornos de producción.

### Estructura de Proyecto
El código está organizado de forma modular para facilitar la escalabilidad y el mantenimiento:
- `/api`: Configuración centralizada del cliente Axios y servicios de datos.
- `/context`: Gestión de estados globales, como la persistencia de la sesión de autenticación.
- `/pages`: Vistas principales de la aplicación, desacopladas de la lógica pesada de componentes.
- `/components`: Elementos de UI reutilizables y atómicos.

---

## 📋 Funcionalidades Clave

- **Dashboard Dinámico**: Visualización interactiva de métricas críticas y alertas automáticas de stock bajo.
- **Búsqueda Avanzada**: Sistema de filtrado multidimensional parametrizado por marca, categoría y compatibilidad de vehículos.
- **Gestión de Seguridad**: Flujos completos de autenticación (Login/Registro) con protección de rutas privadas (Auth Guards).

---

## 🚀 Instalación y Desarrollo

### Requisitos
- Node.js (v18+)
- pnpm (recomendado) o npm

### Pasos
1. **Instalar dependencias**:
   ```bash
   pnpm install
   ```
2. **Iniciar servidor de desarrollo**:
   ```bash
   pnpm dev
   ```
3. **Construir para producción**:
   ```bash
   pnpm build
   ```

---

## 💡 Observación Técnica
La comunicación con el backend se realiza a través de `src/api/client.ts`. 

> [!TIP]
> **Mejor Práctica**: Asegúrate siempre de que la URL de la API se gestione mediante variables de entorno (ej. `import.meta.env.VITE_API_URL`). Esto permite una orquestación flexible entre entornos (desarrollo, staging, producción) sin modificar el código fuente.

---

## Estilo Visual
Se utiliza **Pico.css** para asegurar un diseño limpio y moderno sin la sobrecarga de frameworks más pesados. La interfaz está optimizada para la productividad administrativa, ofreciendo una experiencia profesional y ágil.
