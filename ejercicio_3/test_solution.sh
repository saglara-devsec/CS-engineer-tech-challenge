#!/bin/bash
# ============================================================================
# Script de validación para el Desafío SQL #3
# Ejecuta el script SQLite y muestra los resultados
# ============================================================================

set -e  # Salir si hay errores

DB_FILE="test_database.db"
SQL_FILE="test_solution.sqlite.sql"

echo "============================================================================"
echo "Validación del Desafío SQL #3 - Reporte de fallos en campañas"
echo "============================================================================"
echo ""

# Verificar que sqlite3 esté instalado
if ! command -v sqlite3 &> /dev/null; then
    echo "❌ ERROR: sqlite3 no está instalado."
    echo "   Instala sqlite3 con: brew install sqlite3 (macOS) o apt-get install sqlite3 (Linux)"
    exit 1
fi

# Eliminar base de datos anterior si existe
if [ -f "$DB_FILE" ]; then
    echo "🗑️  Eliminando base de datos anterior..."
    rm "$DB_FILE"
fi

# Verificar que el archivo SQL existe
if [ ! -f "$SQL_FILE" ]; then
    echo "❌ ERROR: No se encuentra el archivo $SQL_FILE"
    exit 1
fi

echo "📊 Ejecutando script de validación..."
echo ""

# Ejecutar el script SQL
sqlite3 "$DB_FILE" < "$SQL_FILE"

echo ""
echo "============================================================================"
echo "✅ Validación completada"
echo "============================================================================"
echo ""
echo "Base de datos creada: $DB_FILE"
echo ""
echo "Para explorar la base de datos manualmente:"
echo "  sqlite3 $DB_FILE"
echo ""

