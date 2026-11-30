# Brief: Monitoreo de Ofertas Laborales Remotas vs. Presenciales

## Problema que resuelve
Eliminar la revisión manual de portales de empleo para dar visibilidad diaria y confiable sobre cómo evoluciona la proporción de ofertas laborales remotas frente a las presenciales según el rol y la ubicación.

## Los 8 campos del brief

* **Usuario:** Líder de Talento Humano y Operaciones (toma de decisiones sobre modalidad laboral y reclutamiento)
* **Fuente:** API REST pública de Arbeitnow (`https://www.arbeitnow.com/api/job-board-api`), formato JSON paginado (`?page=1, 2, ...`)
* **Destino:** Tabla consolidada `vacantes_modalidad` (preparada para cargarse en BigQuery tras la orquestación en Apache Airflow)
* **Tres KPI:**
  1. Porcentaje de vacantes remotas vs. presenciales por día de ejecución
  2. Cantidad de vacantes publicadas por etiqueta/categoría (`tags`)
  3. Top 5 ubicaciones con mayor demanda de vacantes presenciales
* **Frecuencia:** Todos los días a las 6:00 a. m. (ejecución diaria automatizada en Airflow)
* **Calidad mínima:** Sin registros duplicados por `slug`, campo `remote` booleano válido (`true`/`false`), `created_at` convertible a fecha/hora válida y sin valores nulos en `slug`, `title` ni `company_name`
* **Terminó bien:** El flujo recorre todas las páginas hasta obtener respuesta vacía con HTTP 200, corre dos veces seguidas sin duplicar registros en destino (idempotencia) y los tres KPI coinciden con una verificación directa del JSON extraído
* **Fuera:** Modelos predictivos de salario o contratación, scraping fuera de la API oficial y almacenamiento de datos personales de candidatos