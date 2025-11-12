# Guía de Reglas de Seguridad para Desarrollo

## 📋 Índice
- [¿Qué son estas reglas?](#qué-son-estas-reglas)
- [¿Por qué son importantes?](#por-qué-son-importantes)
- [Reglas disponibles](#reglas-disponibles)
- [Conceptos clave explicados](#conceptos-clave-explicados)
- [Cómo usar estas reglas](#cómo-usar-estas-reglas)
- [Preguntas frecuentes](#preguntas-frecuentes)

---

## ¿Qué son estas reglas?

Estas son **guías de seguridad** que ayudan a los desarrolladores a escribir código más seguro desde el inicio. Son como un "manual de buenas prácticas" que el asistente de IA (Cursor) sigue automáticamente cuando genera o revisa código.

Piensa en ellas como las **reglas de tránsito para el código**: así como no cruzas en rojo para evitar accidentes, estas reglas evitan que se cometan errores de seguridad comunes.

---

## ¿Por qué son importantes?

### 🛡️ Protección desde el inicio
En lugar de encontrar y arreglar problemas de seguridad después (lo cual es costoso y riesgoso), estas reglas previenen que esos problemas aparezcan en primer lugar.

### 💰 Ahorro de tiempo y dinero
- **Menos errores** = menos tiempo corrigiendo
- **Menos vulnerabilidades** = menos riesgo de ataques
- **Código más limpio** = más fácil de mantener

### 🎯 Enfoque "Secure-by-Default"
"Seguro por defecto" significa que la seguridad no es algo que agregamos después, sino que está incorporada desde el principio en cada línea de código.

---

## Reglas disponibles

### 1️⃣ `secure-by-default-baseline_v1.mdc`
**Para quién:** Cualquier tipo de desarrollo (backend, frontend, APIs, etc.)

**Qué cubre:**
- ✅ Gestión segura de contraseñas y credenciales
- ✅ Validación de datos que llegan de usuarios
- ✅ Protección contra ataques comunes
- ✅ Manejo seguro de errores
- ✅ Buenas prácticas de código

**Cuándo usarla:** Siempre. Es la base para cualquier proyecto.

---

### 2️⃣ `javascript-security-patterns-rules_v1.mdc`
**Para quién:** Desarrolladores que trabajan con JavaScript en MercadoLibre

**Qué cubre:**
- ✅ Reglas específicas para JavaScript
- ✅ Integración con herramientas de MercadoLibre
- ✅ Patrones de seguridad para aplicaciones web
- ✅ Validaciones específicas del ecosistema Meli

**Cuándo usarla:** En proyectos JavaScript/Node.js dentro de MercadoLibre.

---

## Conceptos clave explicados

### 🔐 Secretos y Configuración
**Qué son:** Contraseñas, tokens de acceso, claves de API (como las llaves de tu casa digital)

**La regla:** Nunca escribirlos directamente en el código
- ❌ **Mal:** `password = "miContraseña123"`
- ✅ **Bien:** Usar un sistema de gestión de secretos que los inyecta de forma segura

**Por qué:** Si alguien ve tu código, no debería poder ver tus contraseñas.

**Reglas adicionales:**
- Rotar secretos regularmente y aplicar mínimo alcance/permisos
- Usar configuración basada en variables de entorno
---

### ✅ Validación de Entrada e Inmutabilidad
**Qué es:** Revisar que los datos que llegan a tu aplicación sean correctos y seguros

**La regla:** Nunca confiar en lo que envía el usuario
- ❌ **Mal:** Aceptar cualquier dato sin revisar
- ✅ **Bien:** Verificar tipo, tamaño, formato y contenido usando esquemas estrictos, whitelists, verificación de tipos, límites de longitud y validación de rangos

**Analogía:** Es como un guardia de seguridad que revisa todo lo que entra a un edificio.

**Por qué:** Los usuarios (o atacantes) pueden enviar datos maliciosos para romper tu aplicación.

**Reglas adicionales:**
- Nunca usar expresiones regulares con complejidad exponencial o superlineal en input de usuario
- Siempre validar regexes para resistencia a ReDoS
- Aplicar límites de recursos (tamaño, tiempo, concurrencia, memoria) para prevenir ataques de agotamiento de recursos
- Nunca modificar datos de entrada; preferir funciones puras y crear nuevas estructuras de datos
- Fallar rápido con mensajes de error claros cuando falla la validación

---

### 🚫 Ejecución Dinámica de Código
**Qué es:** Comandos como `eval()` que ejecutan código sobre la marcha

**La regla:** Nunca usar `eval()`, `exec()` o similares
- ❌ **Mal:** `eval(codigoDelUsuario)`
- ✅ **Bien:** Usar alternativas seguras y predefinidas

**Por qué:** Es como dejar que un extraño escriba las instrucciones que tu programa va a seguir. Muy peligroso.

**Reglas adicionales:**
- Nunca usar patrones de reflexión peligrosos que puedan llevar a inyección de código
- Nunca usar `innerHTML`. Si es absolutamente necesario, sanitizar contenido con una librería aprobada (e.g., DOMPurify) y habilitar Trusted Types

---

### 📊 Serialización y Escape
**Qué es:** Convertir datos de forma segura antes de mostrarlos en HTML, JavaScript, etc.

**La regla:** Siempre escapar/serializar antes de renderizar
- ❌ **Mal:** Insertar datos del usuario directamente en HTML
- ✅ **Bien:** Usar librerías que convierten los datos de forma segura

**Por qué:** Previene ataques de inyección (XSS) donde alguien podría ejecutar código malicioso en tu página.

**Reglas adicionales:**
- Siempre escapar y serializar todas las salidas antes de renderizar en HTML, JavaScript, SQL, CSV o cualquier otro formato
- Nunca inyectar JSON crudo u objetos JavaScript en templates, respuestas HTML o código del lado del cliente sin serialización apropiada
- Siempre usar serializadores seguros (e.g., `serialize-javascript`) para prevenir vulnerabilidades de inyección

---

### 🔍 Logs y Errores
**La regla:** Nunca mostrar información sensible en logs o mensajes de error
- ❌ **Mal:** `Error: Password "abc123" is incorrect`
- ✅ **Bien:** `Error: Invalid credentials`

**Por qué:** Los logs pueden ser vistos por muchas personas; no deben contener secretos.

**Reglas adicionales:**
- Nunca exponer información sensible (secretos, PII, tokens, credenciales) en logs, mensajes de error, trazas de excepciones o respuestas visibles al usuario
- Siempre proporcionar mensajes de error claros y accionables sin revelar detalles internos de implementación
- Nunca exponer stack traces a usuarios finales; registrar trazas detalladas internamente con redacción apropiada
- Siempre manejar errores de forma segura y predecible

---

### 🔑 Autenticación y Autorización
**Autenticación:** ¿Quién eres? (Login con usuario y contraseña)

**Autorización:** ¿Qué puedes hacer? (Permisos y roles)

**La regla:** Siempre verificar ambas cosas en el servidor
- ❌ **Mal:** Confiar en que el usuario dice quién es
- ✅ **Bien:** Verificar identidad y permisos en cada acción

**Por qué:** Un usuario podría mentir sobre quién es o qué permisos tiene.

**Reglas adicionales:**
- Siempre usar mecanismos de autenticación estándar y SDKs oficiales
- Siempre autorizar cada acción y acceso a recursos a nivel de backend
- Siempre aplicar principio de mínimo privilegio por defecto
- Nunca confiar en identificadores proporcionados por el usuario directamente; siempre recuperar la identidad del usuario desde fuentes seguras y no manipulables

---

### 🏢 Lógica de Negocio y Gestión de Estado
**La regla:** Validar workflows y transiciones de estado en el servidor
- ❌ **Mal:** Confiar en validación del lado del cliente para lógica crítica
- ✅ **Bien:** Validar todo en el servidor

**Reglas adicionales:**
- Siempre validar workflows de negocio y transiciones de estado en el servidor
- Nunca confiar en validación del lado del cliente para lógica de negocio crítica
- Nunca manipular estado global o variables dentro de contextos de request
- Siempre asegurar que las operaciones sean idempotentes cuando sea aplicable

---

### 🌐 HTTP y Seguridad de Red
**La regla:** Usar métodos HTTP apropiados y configurar seguridad correctamente
- ❌ **Mal:** Usar GET para operaciones que modifican estado
- ✅ **Bien:** Usar POST/PUT/DELETE para modificaciones

**Reglas adicionales:**
- Nunca usar el método GET para operaciones que modifican estado o datos
- Nunca establecer o modificar headers HTTP relacionados con seguridad (e.g., `Content-Security-Policy`, `Strict-Transport-Security`, `X-Frame-Options`) si están gestionados centralmente
- Nunca configurar CORS a menos que sea absolutamente necesario y se entiendan los riesgos de seguridad; cuando sea requerido, comenzar desde la configuración más restrictiva
- Nunca enviar o recibir headers HTTP personalizados a menos que estén explícitamente aprobados
- Nunca incluir código que debilite la configuración de Content Security Policy (CSP)

---

### 🌐 Ataques SSRF (Server-Side Request Forgery)
**Qué es:** Cuando un atacante hace que tu servidor haga peticiones a lugares no autorizados

**La regla:** Validar todos los destinos externos contra una lista de permitidos
- ❌ **Mal:** `fetch(urlDelUsuario)`
- ✅ **Bien:** Verificar que la URL esté en tu lista de destinos confiables

**Analogía:** Es como si alguien te pidiera que llames a un número de teléfono sin verificar si es legítimo.

**Reglas adicionales:**
- Nunca pasar input controlado por el usuario directamente a clientes HTTP (`fetch`, `axios`, `http.request`) o resolución DNS
- Siempre validar todos los destinos externos contra una allowlist estática o patrones confiables
- Siempre aplicar restricciones de egress por defecto

---

### 💻 CLI y Servicios Externos (GenAI, APIs de terceros)
**La regla:** Manejar secretos y comunicación con servicios externos de forma segura
- ❌ **Mal:** Aceptar tokens vía flags de CLI
- ✅ **Bien:** Obtener secretos por entorno/secret manager

**Reglas adicionales:**
- Nunca aceptar secretos (tokens, credenciales) vía flags de CLI o argumentos posicionales; siempre obtenerlos por entorno/secret manager
- Siempre usar HTTPS con verificación TLS; nunca deshabilitar validación de certificados o usar HTTP plano
- Siempre configurar timeouts de cliente (conexión/lectura) y límites de tamaño de respuesta para peticiones HTTP salientes
- Siempre restringir redirecciones HTTP a mismo host/allowlist; nunca seguir redirecciones a dominios no permitidos
- Siempre definir un `User-Agent` explícito sin datos sensibles; nunca incluir secretos en cabeceras o mensajes de error
- Nunca interpolar dominios o rutas desde input de usuario; siempre validar destinos contra allowlist estática (host y ruta)
- Siempre aplicar reintentos con backoff exponencial y jitter solo para operaciones seguras/idempotentes y ante `429/5xx`, con número máximo de intentos acotado
- Nunca loggear cuerpos completos de request/response a terceros ni cabeceras sensibles; siempre redactar tokens y datos potencialmente sensibles
- Siempre limitar y normalizar payloads enviados a terceros: tamaño máximo, normalización a UTF‑8 y rechazo de contenido binario/controversial según políticas
- Siempre documentar proveedor, endpoint, modelo/servicio permitido y las implicancias de compartir datos; nunca enviar PII/secretos a proveedores externos salvo autorización explícita y controles de minimización
- Siempre mantener una allowlist de modelos/recursos de IA permitidos; nunca permitir selección libre de modelos/IDs desde input sin validación previa
- Siempre emitir errores de CLI a `stderr` con códigos de salida estables (p.ej., 2=input, 3=red/API, 4=respuestas inválidas) y mensajes claros sin trazas internas
- Siempre ofrecer modo `--verbose` seguro que excluya payloads y secretos; nunca exponer detalles internos o credenciales en salida estándar o logs
- Siempre considerar circuit breakers ante fallos repetidos del proveedor externo para evitar cascadas y abuso involuntario

---

### 💉 Inyección SQL y Base de Datos
**Qué es:** Cuando un atacante inserta comandos maliciosos en tus consultas de base de datos

**La regla:** Usar consultas parametrizadas, nunca concatenar SQL
- ❌ **Mal:** `"SELECT * FROM users WHERE id = " + userId`
- ✅ **Bien:** Usar ORM o queries parametrizadas

**Por qué:** Un atacante podría escribir `userId = "1 OR 1=1"` y ver todos los usuarios.

**Reglas adicionales:**
- Nunca usar queries SQL crudas concatenadas con input de usuario
- Siempre usar queries parametrizadas o abstracciones ORM (e.g., Sequelize, Knex) para prevenir vulnerabilidades de inyección
- Nunca incluir datos sensibles en query strings o queries de base de datos que puedan ser loggeadas
- Siempre revisar migraciones de base de datos por implicaciones de seguridad
- Nunca usar construcción dinámica de SQL con concatenación de strings o interpolación; siempre usar prepared statements con placeholders
- Nunca ejecutar statements SQL desde input controlado por el usuario (e.g., `EXEC`, `EXECUTE IMMEDIATE`, `sp_executesql`)
- Siempre validar y sanitizar nombres de tablas, nombres de columnas e identificadores de base de datos usando whitelists al construir queries dinámicas
- Siempre usar nombres de columnas explícitos en statements SELECT; nunca usar `SELECT *` en queries de producción a menos que sea absolutamente necesario
- Siempre hacer cumplir tipos de datos apropiados y constraints en definiciones de esquema para prevenir ataques de confusión de tipos
- Siempre aplicar cláusulas LIMIT para prevenir agotamiento de recursos por grandes conjuntos de resultados
- Siempre validar que los tipos de datos de entrada coincidan con los tipos de columna esperados antes de ejecutar queries
- Nunca exponer información de esquema de base de datos, detalles de error o estructura interna en mensajes de error
- Siempre usar cuentas de usuario de base de datos con mínimo privilegio con permisos mínimos requeridos
- Siempre validar y sanitizar todos los valores en operaciones INSERT, UPDATE y DELETE
- Nunca usar funciones de base de datos que ejecuten comandos del sistema o accedan al sistema de archivos a menos que sea absolutamente necesario y esté apropiadamente asegurado
- Siempre usar transacciones apropiadamente y manejar rollbacks de forma segura sin exponer información sensible
- Siempre validar relaciones de foreign key y hacer cumplir constraints de integridad referencial
- Nunca almacenar datos sensibles (contraseñas, tokens, PII) en texto plano; siempre usar encriptación o hashing apropiado
- Siempre implementar constraints FOREIGN KEY directamente en definiciones de esquema; nunca dejarlos como comentarios o notas "para producción"
- Siempre crear constraints INDEX apropiados para columnas frecuentemente consultadas y foreign keys; nunca dejarlos como comentarios o notas "para producción"
- Siempre implementar constraints CHECK para validar formatos de datos (e.g., formatos de fecha, formatos de email) y valores permitidos (e.g., enums de estado); nunca dejarlos como comentarios o notas "para producción"
- Siempre usar constraints CHECK incluso cuando se use VARCHAR para campos de fecha/hora para validar formato; documentar que DATETIME/TIMESTAMP sería preferido pero implementar validación de todas formas

---

### 📁 Manejo de Archivos
**La regla:** Validar tipo, tamaño y contenido; renombrar con IDs únicos
- ❌ **Mal:** Guardar archivo con el nombre que envió el usuario
- ✅ **Bien:** Validar extensión, tamaño, y renombrar con UUID

**Por qué:** Un atacante podría subir un archivo malicioso o con un nombre que rompa tu sistema.

**Reglas adicionales:**
- Nunca aceptar subidas de archivos sin validar tipo, tamaño, nombre y contenido
- Siempre renombrar archivos subidos con UUIDs o ULIDs seguros antes de almacenar
- Nunca servir archivos directamente desde directorios accesibles por web
- Siempre considerar escanear archivos por malware cuando sea aplicable

---

### 🎲 Aleatoriedad Criptográfica
**Qué es:** Generar números aleatorios para tokens, IDs, etc.

**La regla:** Usar generadores seguros, no `Math.random()`
- ❌ **Mal:** `Math.random()` (predecible)
- ✅ **Bien:** `crypto.randomUUID()` (impredecible)

**Por qué:** Los números "aleatorios" débiles pueden ser adivinados por atacantes.

**Reglas adicionales:**
- Nunca usar primitivos criptográficos inseguros o deprecados
- Nunca usar generadores aleatorios débiles (e.g., `Math.random`) para tokens, IDs, seeds o cualquier valor sensible a la seguridad
- Siempre usar generadores aleatorios criptográficamente seguros (e.g., `crypto.randomUUID()`, `crypto.randomBytes()`)
- Evitar generar identificadores de recursos secuenciales o predecibles; siempre usar UUIDs o ULIDs

---

### 🔒 Privacidad y Protección de Datos
**La regla:** Minimizar recolección y proteger datos sensibles
- ❌ **Mal:** Recolectar más datos de los necesarios
- ✅ **Bien:** Minimizar recolección y aplicar políticas de retención

**Reglas adicionales:**
- Siempre minimizar recolección y retención de datos
- Nunca recibir o procesar datos PII, tokens de acceso, secretos o credenciales a través de query parameters o URLs
- Nunca exponer datos sensibles (tokens, credenciales, configuración interna) en objetos JavaScript, variables globales o HTML renderizado para uso del lado del cliente
- Siempre encriptar datos en tránsito y, cuando sea aplicable, en reposo
- Siempre aplicar políticas de retención mínima de datos

---

### 📊 Observabilidad y Defensa
**La regla:** Implementar controles de seguridad y monitoreo
- ✅ Implementar rate limiting, estrategias de backoff y circuit breakers
- ✅ Auditar acciones sensibles y mantener trails de auditoría
- ✅ Configurar alertas para comportamiento anómalo

---

### 📦 Dependencias y Proceso de Build
**Qué son:** Librerías y paquetes externos que usa tu proyecto

**La regla:** Auditar antes de agregar; mantener versiones actualizadas
- ✅ Revisar vulnerabilidades conocidas
- ✅ Usar versiones fijas (no "última versión")
- ✅ Configurar alertas de seguridad

**Por qué:** Una librería vulnerable puede comprometer todo tu proyecto.

**Reglas adicionales:**
- Siempre auditar dependencias antes de agregarlas o actualizarlas
- Siempre usar builds reproducibles con versiones de dependencias bloqueadas
- Siempre configurar pre-commit hooks y pipelines CI con linters, tests, detección de secretos y checks para patrones peligrosos (eval/exec)
- Nunca agregar dependencias sin revisión de seguridad

---

### 🧪 Testing
**La regla:** Escribir tests comprehensivos que cubran funcionalidad, casos extremos y propiedades de seguridad
- ✅ Escribir tests comprehensivos cubriendo funcionalidad, casos extremos, escenarios de error, inmutabilidad y propiedades de seguridad
- ✅ Asegurar que los tests sean determinísticos y reproducibles
- ✅ Siempre testear que los datos de entrada no sean mutados por las funciones

---

## Cómo usar estas reglas

### Para Desarrolladores

1. **Copia el archivo de reglas** que necesites a la carpeta `.cursor/rules/` de tu proyecto
2. **Asegúrate de que tenga** `alwaysApply: true` en el encabezado
3. **Cursor aplicará las reglas automáticamente** cuando generes o edites código
4. **Revisa las sugerencias** que el asistente te haga basándose en estas reglas

### Para Project Managers / Product Owners

1. **Incluye estas reglas** como requisito en la definición de "Done" de tus historias
2. **Solicita code reviews** que verifiquen el cumplimiento de estas reglas
3. **Educa al equipo** sobre la importancia de la seguridad desde el inicio

### Para Auditores / Security Team

1. **Usa estas reglas como checklist** durante auditorías de código
2. **Verifica que los proyectos** tengan estas reglas configuradas
3. **Reporta desviaciones** y trabaja con los equipos para corregirlas

---

## Preguntas frecuentes

### ❓ ¿Estas reglas hacen mi código 100% seguro?
No. Son una capa importante de protección, pero la seguridad requiere múltiples capas: code reviews, testing, monitoreo, etc.

### ❓ ¿Puedo modificar estas reglas?
Sí, pero con cuidado. Si necesitas adaptar una regla, consulta con tu equipo de seguridad primero.

### ❓ ¿Qué pasa si violo una regla?
Cursor te alertará y sugerirá una alternativa más segura. Escucha esas sugerencias.

### ❓ ¿Estas reglas aplican a todos los lenguajes?
`secure-by-default-baseline_v1.mdc` aplica a cualquier lenguaje. Las reglas específicas de JavaScript solo aplican a proyectos JS/Node.js.

### ❓ ¿Cómo sé si estoy usando las reglas correctamente?
- Cursor te dará feedback automático
- Haz code reviews con tu equipo
- Ejecuta herramientas de análisis estático (linters, SAST)
- Realiza pruebas de seguridad periódicas

### ❓ ¿Estas reglas ralentizan el desarrollo?
Al principio puede parecer que sí, pero a largo plazo **ahorran tiempo** al prevenir bugs y vulnerabilidades que serían costosos de arreglar después.

---

## 📚 Recursos adicionales

- **OWASP Top 10:** Lista de las vulnerabilidades más comunes en aplicaciones web
- **CWE (Common Weakness Enumeration):** Catálogo de debilidades de seguridad en software
- **Documentación de tu empresa:** Consulta las políticas de seguridad específicas de tu organización

---

## 🤝 Contribuir

Si encuentras que falta alguna regla importante o tienes sugerencias de mejora:

1. Consulta con tu equipo de seguridad
2. Propón cambios mediante pull request
3. Documenta el por qué de cada cambio

---

## 📞 Contacto

Si tienes dudas sobre estas reglas o necesitas ayuda para implementarlas, contacta a tu equipo de seguridad o arquitectura.

---

**Última actualización:** Noviembre 2025  
**Versión:** 1.0  
**Mantenido por:** Ser Yi Roberto

