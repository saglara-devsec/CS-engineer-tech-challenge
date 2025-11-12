# Solución Técnica - Challenge Mercado Libre DataSerc

## 📋 Información General

Este documento describe la estructura de la solución y cómo ejecutar cada ejercicio.

---

## 📁 Estructura de la Entrega

```
entrega/
├── README.md                    # Este archivo
├── ejercicio_1/                # Ejercicio 1: Buscaminas
├── ejercicio_2/                # Ejercicio 2: API REST - Mejor Serie por Género
├── ejercicio_3/                # Ejercicio 3: SQL - Reporte de fallos en campañas
└── ejercicio_4/                # Ejercicio 4: CLI - Resumen de texto con IA
```

---

## 🎯 Ejercicio 1: Buscaminas - Número de Minas Vecinas

### Archivos incluidos:
- `solution_minesweeper.py` - Solución del ejercicio
- `test_solution_minesweeper.py` - Tests unitarios
- `README.md` - Documentación y ejemplos de uso

### Ejecutar Tests:
```bash
cd ejercicio_1
pytest test_solution_minesweeper.py
```

### Ejecutar Solución:
```python
from solution_minesweeper import count_neighbouring_mines

board = [[0,1,0,0],[0,0,1,0],[0,1,0,1],[1,1,0,0]]
result = count_neighbouring_mines(board)
print(result)
# Salida: [[1,9,2,1],[2,3,9,2],[3,9,4,9],[9,9,3,1]]
```

---

## 🎯 Ejercicio 2: API REST - Mejor Serie por Género

### Archivos incluidos:
- `solution_best_in_genre.py` - Solución principal
- `solution_best_in_genre_time_script.py` - Script con análisis de tiempo
- `test_solution_best_in_genre.py` - Tests unitarios
- `ejemplo_uso.py` - Ejemplos de uso
- `COMO_EJECUTAR.md` - Guía detallada de ejecución
- `README.md` - Documentación general
- `EXPLICACIONES_SOLUCION.md` - Explicaciones detalladas
- `EXPLICACION_V3.md` - Explicaciones de la versión 3

### Requisitos:
```bash
pip install requests pytest
```

### Ejecutar Tests:
```bash
cd ejercicio_2
pytest test_solution_best_in_genre.py
```

### Ejecutar Solución:
```bash
cd ejercicio_2
python solution_best_in_genre.py Action
# O con otros géneros:
python solution_best_in_genre.py "Sci-Fi"
python solution_best_in_genre.py Comedy
```

### Ver ejemplos de uso:
```bash
cd ejercicio_2
python ejemplo_uso.py
```

**Nota:** La solución requiere conexión a internet para acceder a la API de HackerRank.

---

## 🎯 Ejercicio 3: SQL - Reporte de fallos en campañas publicitarias

### Archivos incluidos:
- `applicant_query.sql` - Solución completa con creación de tablas, validaciones y consulta
- `test_solution.sqlite.sql` - Script de validación para SQLite
- `test_solution.sh` - Script bash para ejecutar la validación automáticamente
- `README.md` - Documentación detallada con explicaciones de seguridad
- `PROMPT.md` - Prompt con consideraciones de seguridad SQL

### Requisitos:
- SQLite3 instalado

### Ejecutar Validación:
```bash
cd ejercicio_3
chmod +x test_solution.sh
./test_solution.sh
```

### Ejecutar Solución Manualmente:
```bash
cd ejercicio_3
sqlite3 test_database.db < applicant_query.sql
```

### Resultado Esperado:
```
customer          failures
Whitney Ferrero  6
```

**Nota importante:** Solo debe aparecer Whitney Ferrero con 6 fallos. Dickie Romera tiene exactamente 3 fallos, por lo que NO debe aparecer (la condición es `> 3`, no `>= 3`).

### Características de Seguridad Implementadas:
- ✅ Foreign Key constraints para integridad referencial
- ✅ CHECK constraints para validación de formatos y valores
- ✅ Índices para optimización de consultas
- ✅ Validación de formato de fecha (VARCHAR con patrón)
- ✅ Validación de valores permitidos en campos críticos

---

## 🎯 Ejercicio 4: CLI - Resumen de texto con IA

### Archivos incluidos:
- `solution_summarizer.go` - Solución en Go
- `test_solution.sh` - Script de test completo
- `test_short.txt` - Archivo de prueba para resumen corto
- `test_medium.txt` - Archivo de prueba para resumen de párrafo
- `test_bullet.txt` - Archivo de prueba para resumen en viñetas
- `test_prompt_injection.txt` - Archivo de prueba para validación de seguridad
- `README_TESTS.md` - Documentación de tests

### Requisitos:
- Go 1.22 o superior instalado
- Conexión a internet (para acceder a la API de Hugging Face)
- (Opcional) Variable de entorno `HF_API_TOKEN` para mejor rendimiento

### Compilar:
```bash
cd ejercicio_4
go build -o summarizer solution_summarizer.go
```

### Ejecutar Tests:
```bash
cd ejercicio_4
chmod +x test_solution.sh
./test_solution.sh
```

### Ejecutar Solución:
```bash
cd ejercicio_4

# Resumen corto
go run solution_summarizer.go --input test_short.txt --type short

# Resumen de párrafo
go run solution_summarizer.go --input test_medium.txt --type medium

# Resumen en viñetas
go run solution_summarizer.go --input test_bullet.txt --type bullet

# Con verbose
go run solution_summarizer.go --input test_short.txt --type short --verbose

# Con argumento posicional
go run solution_summarizer.go -t short test_short.txt
```

### Tipos de Resumen Soportados:
- `short`: Resumen corto (1-2 oraciones)
- `medium`: Resumen de párrafo (3-5 oraciones)
- `bullet`: Resumen en viñetas (lista con puntos)

---

## 🧪 Ejecutar Todos los Tests

### Python (Ejercicios 1 y 2):
```bash
# Desde la raíz del proyecto original
pytest ejercicio_1/ ejercicio_2/
```

### SQL (Ejercicio 3):
```bash
cd ejercicio_3
./test_solution.sh
```

### Go (Ejercicio 4):
```bash
cd ejercicio_4
./test_solution.sh
```

---

## 📝 Notas Importantes

1. **Dependencias:**
   - Python 3.11 o superior con `requests` y `pytest`
   - SQLite3
   - Go 1.22 o superior

2. **Configuración del Proyecto (Python):**
   - El proyecto incluye un archivo `pyproject.toml` en la raíz que configura:
     - Dependencias del proyecto (`requests>=2.31.0`)
     - Dependencias de desarrollo (`pytest`, `pytest-cov`, `ruff`, `black`, `pre-commit`)
     - Configuración de pytest para ejecutar tests en `ejercicio_1` y `ejercicio_2`
     - Configuración de ruff (linter) y black (formateador)
     - Configuración de coverage con umbral mínimo del 80%
   - Para instalar dependencias:
     ```bash
     pip install -e .
     # O para desarrollo:
     pip install -e ".[dev]"
     ```
   - Para ejecutar tests desde la raíz:
     ```bash
     pytest
     ```

3. **Conexión a Internet:**
   - Ejercicio 2 requiere conexión para acceder a la API de HackerRank
   - Ejercicio 4 requiere conexión para acceder a la API de Hugging Face

4. **Permisos de Ejecución:**
   - Los scripts `.sh` pueden requerir permisos de ejecución: `chmod +x script.sh`

5. **Documentación:**
   - Cada ejercicio incluye su propio README con instrucciones detalladas
   - Los archivos de documentación adicionales están incluidos para referencia

---

**Fecha de creación de esta entrega:** Noviembre 2025

