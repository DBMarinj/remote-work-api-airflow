# Modelo de datos — vacantes remotas vs. presenciales (Arbeitnow API)

Este documento describe los archivos/conjuntos de datos del proyecto, sus columnas, tipos, significado y relaciones.

## 1. Archivos o conjuntos de datos

* **`vacantes_raw.json` (extraccion cruda):** respuesta consolidada de las páginas consultadas en el endpoint de vacantes de Arbeitnow.
* **`vacantes_limpias.json` (dataset limpio):** registros filtrados sin duplicados por `slug` ni campos obligatorios vacíos, con modalidad normalizada.
* **`kpis_resumen` (salida agregada):** métricas calculadas a partir de `vacantes_limpias.json` (totales, porcentajes remoto vs. presencial/híbrido, top de etiquetas y top de ubicaciones presenciales).

## 2. Estructura del dataset (`vacantes_limpias.json`)

| Columna | Tipo | Significado |
| :--- | :--- | :--- |
| `slug` | `string` | Identificador único legible de la vacante en la API; se usa como clave para evitar duplicados. |
| `title` | `string` | Título del cargo publicado. |
| `company_name` | `string` | Nombre de la empresa que publica la vacante. |
| `remote` | `boolean` | Indica si la vacante es remota (`true`) o no remota (`false`). |
| `modalidad` | `string` | Etiqueta legible derivada de `remote` (`"Remoto"` o `"Presencial / Hibrido"`). |
| `location` | `string` | Ciudad, país o región de la vacante (o `"No especificada"` si viene vacío). |
| `tags` | `array<string>` | Lista de etiquetas o categorías asociadas al rol. |
| `created_at` | `integer / string` | Marca de tiempo o fecha de creación reportada por la fuente. |
| `url` | `string` | Enlace a la oferta original. |

## 3. Relaciones entre archivos y entidades

* **`vacantes_raw.json` -> `vacantes_limpias.json`:** relación 1 a N filtrada (cada registro válido y no duplicado de `vacantes_raw.json` produce un objeto en `vacantes_limpias.json`, unido por `slug`).
* **`vacantes_limpias.json` -> `kpis_resumen`:** relación de agregación (los cálculos de modalidad, `tags` y `location` agrupan los registros de `vacantes_limpias.json`).
* **Relación con `tags`:** cada vacante (`slug`) puede tener cero, una o varias etiquetas en `tags` (relación de pertenencia de lista dentro del mismo registro).