#!/bin/bash

# Generar datos iniciales (usuario admin) si no existen
echo "Esperando a que la base de datos esté lista y generando datos iniciales..."
python -m app.initial_data

# Iniciar el servidor FastAPI
echo "Iniciando servidor FastAPI..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000
