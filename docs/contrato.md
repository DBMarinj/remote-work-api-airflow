# Contrato de Fuente: Arbeitnow Job Board API

* **Endpoint:** `https://www.arbeitnow.com/api/job-board-api`
* **Método y autenticación:** `GET` público (sin API key)
* **Paginación:** Parámetro `?page={n}` iniciando en `1` hasta que `data` venga vacío (`[]`)
* **Frecuencia:** Ejecución diaria a las 06:00 a. m. mediante Apache Airflow
* **Manejo de fallas:** Timeout de 15 segundos y reintentos ante respuestas `429` o `5xx`

| Columna (en `data[]`) | Tipo esperado | Obligatoria | Regla / Descripción |
| :--- | :--- | :--- | :--- |
| `slug` | `STRING` | Sí | Identificador único de la vacante (sin nulos ni duplicados) |
| `company_name` | `STRING` | Sí | Nombre de la empresa que publica |
| `title` | `STRING` | Sí | Título del puesto |
| `remote` | `BOOLEAN` | Sí | `true` = Remoto, `false` = Presencial / Híbrido |
| `location` | `STRING` | Sí | Ciudad o ubicación de la vacante |
| `tags` | `ARRAY<STRING>` | No | Etiquetas de rol o tecnología |
| `created_at` | `INTEGER` | Sí | Timestamp Unix convertible a fecha/hora válida |
| `url` | `STRING` | Sí | Enlace oficial de la oferta |