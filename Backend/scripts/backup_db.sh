#!/bin/bash

# Directorio de backups
BACKUP_DIR="./backups"
mkdir -p $BACKUP_DIR

# Fecha para el nombre del archivo
DATE=$(date +%Y%m%d_%H%M%S)
FILE_NAME="backup_autopartes_$DATE.sql"

echo "Iniciando respaldo de base de datos..."

# Ejecutar pg_dump dentro del contenedor
docker exec db_autopartes pg_dump -U postgres autopartes > $BACKUP_DIR/$FILE_NAME

if [ $? -eq 0 ]; then
  echo "Respaldo completado exitosamente: $BACKUP_DIR/$FILE_NAME"
else
  echo "Error al realizar el respaldo"
  exit 1
fi
