-- ============================================================================
-- Script de Validación SQLite para el Desafío SQL #3
-- ============================================================================
-- Este script crea la base de datos, inserta los datos exactos del ejemplo
-- y ejecuta la consulta para validar el resultado esperado.
--
-- Para ejecutar:
--   sqlite3 test_database.db < test_solution.sqlite.sql
--   O desde sqlite3:
--     sqlite3 test_database.db
--     .read test_solution.sqlite.sql
-- ============================================================================

-- Limpiar base de datos si existe (para pruebas)
DROP TABLE IF EXISTS events;
DROP TABLE IF EXISTS campaigns;
DROP TABLE IF EXISTS customers;

-- ============================================================================
-- CREACIÓN DE TABLAS
-- ============================================================================
-- Nota: SQLite no tiene SMALLINT, usa INTEGER. También usa || para concatenación.

CREATE TABLE customers (
    id INTEGER PRIMARY KEY,
    first_name VARCHAR(64) NOT NULL,
    last_name VARCHAR(64) NOT NULL
);

CREATE TABLE campaigns (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL,
    name VARCHAR(64) NOT NULL
);

CREATE TABLE events (
    dt VARCHAR(19) NOT NULL,
    campaign_id INTEGER NOT NULL,
    status VARCHAR(64) NOT NULL
);

-- ============================================================================
-- INSERCIÓN DE DATOS EXACTOS DEL EJEMPLO
-- ============================================================================

-- Customers
INSERT INTO customers (id, first_name, last_name) VALUES
    (1, 'Whitney', 'Ferrero'),
    (2, 'Dickie', 'Romera');

-- Campaigns
INSERT INTO campaigns (id, customer_id, name) VALUES
    (1, 1, 'Upton Group'),
    (2, 1, 'Roob, Hudson and Rippin'),
    (3, 1, 'McCullough, Rempel and Larson'),
    (4, 1, 'Lang and Sons'),
    (5, 2, 'Ruecker, Hand and Haley');

-- Events (datos exactos del ejemplo)
INSERT INTO events (dt, campaign_id, status) VALUES
    -- Eventos con status = 'failure'
    ('2021-12-02 13:52:00', 1, 'failure'),
    ('2021-12-02 08:17:48', 2, 'failure'),
    ('2021-12-02 08:18:17', 2, 'failure'),
    ('2021-12-01 11:55:32', 3, 'failure'),
    ('2021-12-01 06:53:16', 4, 'failure'),
    ('2021-12-02 04:51:09', 4, 'failure'),
    ('2021-12-01 06:34:04', 5, 'failure'),
    ('2021-12-02 03:21:18', 5, 'failure'),
    ('2021-12-01 03:18:24', 5, 'failure'),
    -- Eventos con status = 'success'
    ('2021-12-02 15:32:37', 1, 'success'),
    ('2021-12-01 04:23:20', 1, 'success'),
    ('2021-12-02 06:53:24', 1, 'success'),
    ('2021-12-02 08:01:02', 2, 'success'),
    ('2021-12-01 15:57:19', 2, 'success'),
    ('2021-12-02 16:14:34', 3, 'success'),
    ('2021-12-02 21:56:38', 3, 'success'),
    ('2021-12-01 05:54:43', 4, 'success'),
    ('2021-12-02 17:56:45', 4, 'success'),
    ('2021-12-02 11:56:50', 4, 'success'),
    ('2021-12-02 06:08:20', 5, 'success');

-- ============================================================================
-- VALIDACIÓN: Verificación de datos insertados
-- ============================================================================

-- Verificar conteo de eventos por cliente y status
SELECT 
    '=== VALIDACIÓN: Conteo de eventos por cliente y status ===' AS info;

SELECT 
    c.id,
    c.first_name || ' ' || c.last_name AS customer,
    e.status,
    COUNT(*) AS count
FROM 
    customers c
    INNER JOIN campaigns cam ON c.id = cam.customer_id
    INNER JOIN events e ON cam.id = e.campaign_id
GROUP BY 
    c.id, c.first_name, c.last_name, e.status
ORDER BY 
    c.id, e.status;

-- Verificar solo eventos con status = 'failure'
SELECT 
    '=== VALIDACIÓN: Eventos con status = failure por cliente ===' AS info;

SELECT 
    c.id,
    c.first_name || ' ' || c.last_name AS customer,
    COUNT(*) AS failures
FROM 
    customers c
    INNER JOIN campaigns cam ON c.id = cam.customer_id
    INNER JOIN events e ON cam.id = e.campaign_id
WHERE 
    e.status = 'failure'
GROUP BY 
    c.id, c.first_name, c.last_name
ORDER BY 
    c.id;

-- ============================================================================
-- CONSULTA PRINCIPAL
-- ============================================================================

SELECT 
    '=== CONSULTA PRINCIPAL ===' AS info;

SELECT 
    c.first_name || ' ' || c.last_name AS customer,
    COUNT(*) AS failures
FROM 
    customers c
    INNER JOIN campaigns cam ON c.id = cam.customer_id
    INNER JOIN events e ON cam.id = e.campaign_id
WHERE 
    e.status = 'failure'
GROUP BY 
    c.id, c.first_name, c.last_name
HAVING 
    COUNT(*) > 3
ORDER BY 
    failures DESC;

-- ============================================================================
-- RESULTADO ESPERADO:
-- customer          failures
-- Whitney Ferrero  6
-- ============================================================================
-- 
-- Verificación manual:
-- - Whitney Ferrero (id=1): 
--   - campaign_id 1: 1 failure
--   - campaign_id 2: 2 failures
--   - campaign_id 3: 1 failure
--   - campaign_id 4: 2 failures
--   Total: 6 failures ✓ (debe aparecer)
--
-- - Dickie Romera (id=2):
--   - campaign_id 5: 3 failures
--   Total: 3 failures ✗ (NO debe aparecer, es igual a 3, no mayor que 3)
-- ============================================================================

