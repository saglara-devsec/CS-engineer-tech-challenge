# Ejercicio 1: Buscaminas - Número de Minas Vecinas

## Archivos

- `solution_minesweeper.py` - Solución del ejercicio
- `test_solution_minesweeper.py` - Tests unitarios

## Descripción

Crea una función que recibe una matriz 2D (listas dentro de listas) que representa un tablero de Buscaminas y devuelve otra matriz donde cada celda indica cuántas minas tiene alrededor.

## Ejecutar Tests

```bash
# Desde la raíz del proyecto
pytest ejercicio_1/

# O desde esta carpeta
cd ejercicio_1
pytest
```

## Ejecutar Solución

```python
from solution_minesweeper import count_neighbouring_mines

board = [[0,1,0,0],[0,0,1,0],[0,1,0,1],[1,1,0,0]]
result = count_neighbouring_mines(board)
print(result)
# Salida: [[1,9,2,1],[2,3,9,2],[3,9,4,9],[9,9,3,1]]
```

