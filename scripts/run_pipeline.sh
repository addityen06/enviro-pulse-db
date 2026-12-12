#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"

source .venv/bin/activate
python main.py
psql -d enviropulse -f sql/analytics_queries.sql > reports/latest_sql_analysis.txt