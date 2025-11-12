-- ============================================================================
-- SQL Challenge: Reporte de fallos en campañas publicitarias
-- Objetivo: Mostrar clientes que tengan más de 3 eventos con status = 'failure'
-- ============================================================================

PRAGMA foreign_keys = ON;

CREATE TABLE customers (
    id SMALLINT PRIMARY KEY,
    first_name VARCHAR(64) NOT NULL,
    last_name VARCHAR(64) NOT NULL
);

CREATE TABLE campaigns (
    id SMALLINT PRIMARY KEY,
    customer_id SMALLINT NOT NULL,
    name VARCHAR(64) NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES customers(id)
);

-- Índice para optimizar búsquedas por customer_id
CREATE INDEX idx_campaigns_customer_id ON campaigns(customer_id);

CREATE TABLE events (
    dt VARCHAR(19) NOT NULL,
    campaign_id SMALLINT NOT NULL,
    status VARCHAR(64) NOT NULL,
    FOREIGN KEY (campaign_id) REFERENCES campaigns(id),
    -- Validación de formato de fecha: YYYY-MM-DD HH:MM:SS (aunque dt sea VARCHAR)
    CHECK (LENGTH(dt) = 19 AND dt GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9] [0-9][0-9]:[0-9][0-9]:[0-9][0-9]'),
    -- Validación de valores permitidos para status
    CHECK (status IN ('failure', 'success'))
);

-- Índice compuesto para optimizar consultas por campaign_id y status
CREATE INDEX idx_events_campaign_status ON events(campaign_id, status);

-- ============================================================================
-- INSERCIÓN DE DATOS
-- ============================================================================

INSERT INTO customers (id, first_name, last_name) VALUES
    (1, 'Whitney', 'Ferrero'),
    (2, 'Dickie', 'Romera');

INSERT INTO campaigns (id, customer_id, name) VALUES
    (1, 1, 'Upton Group'),
    (2, 1, 'Roob, Hudson and Rippin'),
    (3, 1, 'McCullough, Rempel and Larson'),
    (4, 1, 'Lang and Sons'),
    (5, 2, 'Ruecker, Hand and Haley');

INSERT INTO events (dt, campaign_id, status) VALUES
    ('2021-12-02 13:52:00', 1, 'failure'),
    ('2021-12-02 08:17:48', 2, 'failure'),
    ('2021-12-02 08:18:17', 2, 'failure'),
    ('2021-12-01 11:55:32', 3, 'failure'),
    ('2021-12-01 06:53:16', 4, 'failure'),
    ('2021-12-02 04:51:09', 4, 'failure'),
    ('2021-12-01 06:34:04', 5, 'failure'),
    ('2021-12-02 03:21:18', 5, 'failure'),
    ('2021-12-01 03:18:24', 5, 'failure'),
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
-- CONSULTA PRINCIPAL
-- ============================================================================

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

-- Resultado esperado:
-- customer          failures
-- Whitney Ferrero  6
