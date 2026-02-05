# Usar una imagen base de Python ligera
FROM python:3.10-slim

# Establecer el directorio de trabajo
WORKDIR /app

# Instalar dependencias del sistema necesarias para psycopg2
RUN apt-get update && apt-get install -y \
    libpq-dev \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copiar el archivo de requisitos
COPY requirements.txt .

# Instalar las dependencias de Python
RUN pip install --no-cache-dir -r requirements.txt

# Copiar el resto del código del backend
COPY . .

# Asegurar permisos del script de inicio
RUN chmod +x start.sh

# Exponer el puerto que usará FastAPI
EXPOSE 8000

# Comando para lanzar el script de inicio
CMD ["./start.sh"]
