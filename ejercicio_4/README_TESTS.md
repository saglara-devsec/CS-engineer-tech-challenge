# Tests para solution_summarizer.go

Este directorio contiene archivos de prueba y un script de test para validar la solución del CLI de resumen de texto.

## Archivos de prueba

- **test_short.txt**: Texto sobre inteligencia artificial (ideal para resumen corto)
- **test_medium.txt**: Texto extenso sobre cambio climático (ideal para resumen de párrafo)
- **test_bullet.txt**: Texto sobre programación (ideal para resumen en viñetas)

## Script de test

El archivo `test_solution.sh` ejecuta una suite completa de tests que valida:

1. ✅ Instalación de Go
2. ✅ Existencia de archivos necesarios
3. ✅ Compilación del programa
4. ✅ Test de resumen tipo "short"
5. ✅ Test de resumen tipo "medium"
6. ✅ Test de resumen tipo "bullet"
7. ✅ Uso de argumento posicional
8. ✅ Flag --verbose
9. ✅ Validación de tipo inválido (código de salida 2)
10. ✅ Validación de archivo inexistente (código de salida 2)
11. ✅ Manejo de errores sin argumentos

## Cómo ejecutar los tests

### Opción 1: Ejecutar el script completo

```bash
cd ejercicio_4
./test_solution.sh
```

### Opción 2: Ejecutar tests manuales

```bash
# Test con resumen corto
go run solution_summarizer.go --input test_short.txt --type short

# Test con resumen medio
go run solution_summarizer.go --input test_medium.txt --type medium

# Test con viñetas
go run solution_summarizer.go --input test_bullet.txt --type bullet

# Test con verbose
go run solution_summarizer.go --input test_short.txt --type short --verbose

# Test con argumento posicional
go run solution_summarizer.go -t short test_short.txt
```

## Requisitos

- Go 1.22 o superior instalado
- Conexión a internet (para acceder a la API de Hugging Face)
- (Opcional) Variable de entorno `HF_API_TOKEN` para mejor rendimiento

## Notas

- Los tests requieren conexión a internet para funcionar correctamente
- Si la API de Hugging Face está sobrecargada, algunos tests pueden fallar temporalmente
- El script captura tanto stdout como stderr para validación completa
- Los códigos de salida se validan según la especificación (1, 2, 3, 4)

## Salida esperada

El script muestra:
- ✅ Tests que pasaron (en verde)
- ✗ Tests que fallaron (en rojo)
- [INFO] Información adicional (en amarillo)
- [TEST] Mensajes de test (en azul)

Al final, muestra un resumen con el total de tests pasados y fallidos.

