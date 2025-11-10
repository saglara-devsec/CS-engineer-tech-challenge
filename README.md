# Minesweeper Challenge - Ejercicio 1

Implementación de la función `count_neighbouring_mines` para el desafío de DataSec de Mercado Libre.

## Descripción

Esta solución implementa un contador de minas adyacentes para un tablero de Buscaminas. La función recibe una matriz 2D donde:
- `0` representa una celda vacía
- `1` representa una mina

Y devuelve una matriz donde:
- Las celdas con minas (`1`) se mapean a `9`
- Las celdas vacías (`0`) contienen el conteo de minas adyacentes (0-8)

## Requisitos

- Python 3.11.6 o superior
- pip (gestor de paquetes de Python)

## Instalación

1. Instalar las dependencias:
```bash
pip install -r requirements.txt
```

2. (Opcional) Instalar pre-commit hooks para validación automática:
```bash
pip install pre-commit
pre-commit install
```

## Uso

### Uso básico

```python
from solution_minesweeper import count_neighbouring_mines

board = [
    [0, 1, 0],
    [0, 0, 0],
    [1, 0, 0]
]

result = count_neighbouring_mines(board)
# Resultado: [[1, 9, 1], [2, 2, 1], [9, 1, 0]]
```

### Ejecutar tests

```bash
pytest test_solution_minesweeper.py -v
```

O con cobertura:

```bash
pytest test_solution_minesweeper.py --cov=solution_minesweeper --cov-report=html
```

## Estructura del Proyecto

```
.
├── solution_minesweeper.py      # Implementación principal
├── test_solution_minesweeper.py # Tests unitarios
├── .pre-commit-config.yaml      # Configuración de pre-commit hooks
├── requirements.txt              # Dependencias de Python
├── pyproject.toml               # Configuración del proyecto
├── SECURE_BY_DEFAULT.md         # Documentación de decisiones de seguridad
└── README.md                    # Este archivo
```

## Características de Seguridad

- ✅ Validación exhaustiva de entrada
- ✅ Inmutabilidad (no modifica la entrada)
- ✅ Sin uso de `eval()` o `exec()`
- ✅ Límites de recursos (máximo 10M celdas)
- ✅ Manejo seguro de errores
- ✅ Type hints y documentación completa

Ver `SECURE_BY_DEFAULT.md` para más detalles sobre las decisiones de seguridad.

## Tests

Los tests cubren:
- Funcionalidad básica
- Casos extremos (1x1, 1xN, Nx1, tableros vacíos)
- Casos de error (entrada inválida, tableros no rectangulares)
- Tableros grandes (pruebas de rendimiento)
- Inmutabilidad (verificación de que la entrada no se modifica)

## Pre-commit Hooks

Los hooks de pre-commit verifican:
- Formato de código (Black)
- Linting (Ruff)
- Detección de `eval()`/`exec()` (bloqueado por seguridad)
- Detección de claves privadas
- Archivos grandes
- Conflictos de merge

## Ejemplos

### Ejemplo 1: Tablero básico
```python
board = [[0, 1, 0], [0, 0, 0], [1, 0, 0]]
result = count_neighbouring_mines(board)
# [[1, 9, 1], [2, 2, 1], [9, 1, 0]]
```

### Ejemplo 2: Tablero 1x1
```python
board = [[1]]
result = count_neighbouring_mines(board)
# [[9]]
```

### Ejemplo 3: Tablero sin minas
```python
board = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
result = count_neighbouring_mines(board)
# [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
```

## Manejo de Errores

La función lanza las siguientes excepciones:

- `TypeError`: Si la entrada no es una lista
- `ValueError`: Si el tablero no es rectangular, contiene valores inválidos, o excede el tamaño máximo

## Rendimiento

- Complejidad temporal: O(N×M) donde N y M son las dimensiones del tablero
- Complejidad espacial: O(N×M) para la matriz de resultado
- Optimizado para tableros de hasta 10,000,000 de celdas

## Licencia

Este código es parte de un desafío técnico y está destinado únicamente para evaluación.
