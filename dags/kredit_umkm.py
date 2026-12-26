"""Jadwal Airflow buat pipeline kredit UMKM.

OJK nerbitin data sebulan sekali, biasanya pertengahan bulan, buat posisi dua bulan
sebelumnya. Dicek tiap Senin pagi, karena bulan-bulan terakhir juga kadang direvisi.
"""

from datetime import datetime, timedelta
from pathlib import Path

from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import DAG

PROYEK = Path(__file__).resolve().parent.parent

with DAG(
    dag_id="kredit_umkm",
    schedule="0 8 * * 1",
    start_date=datetime(2026, 12, 1),
    catchup=False,           # Senin yang kelewat nggak usah diulang, datanya sama aja
    max_active_runs=1,       # dua proses nggak boleh nulis tabel yang sama barengan
    default_args={"retries": 2, "retry_delay": timedelta(minutes=5)},
    doc_md=__doc__,
) as dag:

    def langkah(nama, perintah):
        return BashOperator(
            task_id=nama,
            bash_command="set -euo pipefail; source .venv/bin/activate; " + perintah,
            cwd=str(PROYEK),
        )

    ambil = langkah("ambil_data", "python ambil_data.py")
    muat = langkah("muat_postgres", "python muat_postgres.py")
    # dbt build = bikin tabel + jalanin test. Kalau ada test gagal, ekspor nggak jalan.
    olah = langkah("dbt_build", "cd dbt && dbt build")
    ekspor = langkah("ekspor_dashboard", "python ekspor_dashboard.py")

    ambil >> muat >> olah >> ekspor
