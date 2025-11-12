# Ejercicio 3: SQL - Reporte de fallos en campañas publicitarias

## 📋 Descripción

Este ejercicio requiere crear una consulta SQL que muestre los clientes que tengan **más de 3 eventos** con `status = 'failure'` en sus campañas publicitarias.

## 📁 Archivos

- **`applicant_query.sql`**: Solución completa con creación de tablas, validaciones de seguridad, inserción de datos y consulta principal
- **`test_solution.sqlite.sql`**: Script de validación para SQLite con datos exactos del ejemplo
- **`test_solution.sh`**: Script bash para ejecutar la validación automáticamente
- **`PROMPT.md`**: Prompt con consideraciones de seguridad SQL

## 🚀 Ejecución

### Validación con SQLite

Para validar la solución, ejecuta:

```bash
cd ejercicio_3
./test_solution.sh
```

O manualmente con SQLite:

```bash
sqlite3 test_database.db < applicant_query.sql
```

### Resultado Esperado

```
customer          failures
Whitney Ferrero  6
```

**Nota importante:** Solo debe aparecer Whitney Ferrero con 6 fallos. Dickie Romera tiene exactamente 3 fallos, por lo que **NO debe aparecer** (la condición es `> 3`, no `>= 3`).

## 📊 Datos del Ejemplo

### Customers
- `(1, 'Whitney', 'Ferrero')`
- `(2, 'Dickie', 'Romera')`

### Campaigns
- `(1, 1, 'Upton Group')`
- `(2, 1, 'Roob, Hudson and Rippin')`
- `(3, 1, 'McCullough, Rempel and Larson')`
- `(4, 1, 'Lang and Sons')`
- `(5, 2, 'Ruecker, Hand and Haley')`

### Events
- **9 eventos con `status = 'failure'`** (6 para Whitney Ferrero, 3 para Dickie Romera)
- **11 eventos con `status = 'success'`**


## 📝 Notas Técnicas

- El campo `dt` está definido como `VARCHAR(19)` en el ejemplo, pero en producción debería ser `DATETIME` o `TIMESTAMP`

## ✅ Validación

El script de validación verifica:

1. ✅ Inserción correcta de todos los datos
2. ✅ Conteo de eventos por cliente y status
3. ✅ Resultado final con solo clientes que tienen más de 3 fallos
4. ✅ Validación de constraints (foreign keys, checks)
5. ✅ Uso correcto de índices

Ejecuta `./test_solution.sh` para ver la validación completa.

## 📚 Referencias

Para más detalles sobre reglas de seguridad SQL, consulta:
- `secure-by-default-baseline_v1.mdc` en la raíz del proyecto
- `PROMPT.md` para el prompt completo con consideraciones de seguridad
