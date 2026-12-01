from datetime import datetime, timedelta
import json
from pathlib import Path
import urllib.request

from airflow import DAG
from airflow.operators.python import PythonOperator

API_URL = "https://www.arbeitnow.com/api/job-board-api"
DATA_DIR = Path("/opt/airflow/dags/data")


def traer_vacantes(**context):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    todas_las_vacantes = []
    pagina = 1

    while True:
        url = f"{API_URL}?page={pagina}"
        with urllib.request.urlopen(url, timeout=15) as respuesta:
            payload = json.loads(respuesta.read().decode("utf-8"))
        lote = payload.get("data", [])
        if not lote:
            break
        todas_las_vacantes.extend(lote)
        pagina += 1

    ruta_raw = DATA_DIR / "vacantes_raw.json"
    ruta_raw.write_text(json.dumps(todas_las_vacantes, ensure_ascii=False), encoding="utf-8")
    return str(ruta_raw)


def limpiar_vacantes(**context):
    ti = context["ti"]
    ruta_raw = Path(ti.xcom_pull(task_ids="traer_vacantes"))
    registros = json.loads(ruta_raw.read_text(encoding="utf-8"))

    limpios = []
    vistos = set()

    for item in registros:
        slug = item.get("slug")
        titulo = item.get("title")
        empresa = item.get("company_name")
        if not slug or not titulo or not empresa:
            continue
        if slug in vistos:
            continue
        vistos.add(slug)

        es_remoto = bool(item.get("remote", False))
        limpios.append({
            "slug": slug,
            "title": titulo.strip(),
            "company_name": empresa.strip(),
            "remote": es_remoto,
            "modalidad": "Remoto" if es_remoto else "Presencial / Hibrido",
            "location": (item.get("location") or "No especificada").strip(),
            "tags": item.get("tags") or [],
            "created_at": item.get("created_at"),
            "url": item.get("url"),
        })

    ruta_limpia = DATA_DIR / "vacantes_limpias.json"
    ruta_limpia.write_text(json.dumps(limpios, ensure_ascii=False), encoding="utf-8")
    return str(ruta_limpia)


def contar_kpis(**context):
    ti = context["ti"]
    ruta_limpia = Path(ti.xcom_pull(task_ids="limpiar_vacantes"))
    vacantes = json.loads(ruta_limpia.read_text(encoding="utf-8"))

    total = len(vacantes)
    remotas = sum(1 for v in vacantes if v["remote"])
    presenciales = total - remotas

    pct_remotas = round((remotas / total) * 100, 2) if total else 0.0
    pct_presenciales = round((presenciales / total) * 100, 2) if total else 0.0

    conteo_tags = {}
    conteo_ubicacion_presencial = {}

    for v in vacantes:
        for tag in v["tags"]:
            conteo_tags[tag] = conteo_tags.get(tag, 0) + 1
        if not v["remote"]:
            ub = v["location"]
            conteo_ubicacion_presencial[ub] = conteo_ubicacion_presencial.get(ub, 0) + 1

    top_tags = sorted(conteo_tags.items(), key=lambda x: x[1], reverse=True)[:5]
    top_presenciales = sorted(conteo_ubicacion_presencial.items(), key=lambda x: x[1], reverse=True)[:5]

    print(f"Total vacantes limpias: {total}")
    print(f"Remotas: {remotas} ({pct_remotas}%) | Presenciales/Hibrido: {presenciales} ({pct_presenciales}%)")
    print(f"Top 5 tags: {top_tags}")
    print(f"Top 5 ubicaciones presenciales: {top_presenciales}")


default_args = {
    "owner": "data-eng",
    "retries": 2,
    "retry_delay": timedelta(seconds=15),
}

with DAG(
    dag_id="monitoreo_vacantes_remotas_presenciales",
    description="Extrae vacantes de Arbeitnow, limpia duplicados/nulos y calcula KPI de modalidad",
    start_date=datetime(2026, 11, 1),
    schedule="0 6 * * *",
    catchup=False,
    default_args=default_args,
    tags=["rrhh", "operaciones", "api", "vacantes"],
) as dag:
    t_traer = PythonOperator(
        task_id="traer_vacantes",
        python_callable=traer_vacantes,
    )
    t_limpiar = PythonOperator(
        task_id="limpiar_vacantes",
        python_callable=limpiar_vacantes,
    )
    t_contar = PythonOperator(
        task_id="contar_kpis",
        python_callable=contar_kpis,
    )

    t_traer >> t_limpiar >> t_contar