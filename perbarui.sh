#!/usr/bin/env bash
# Jalanin seluruh pipeline. Aman diulang, dan berhenti di langkah pertama yang gagal.
set -euo pipefail
cd "$(dirname "$0")"
[ -d .venv ] && source .venv/bin/activate

python ambil_data.py
python muat_postgres.py
(cd dbt && dbt build)
python ekspor_dashboard.py
