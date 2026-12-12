# EnviroPulse DB — Multi-Source Data Engineering & SQL Analytics System

End-to-end Python and SQL data management pipeline ingesting REST API JSON, CSV, and XML feeds into a normalized 3NF PostgreSQL warehouse with MySQL operational audit logging and automated report generation.

## Architecture
1. **Extract (`src/extractors.py`)**: Object-oriented extractors for CSV city metadata, XML weather advisories, and Open-Meteo REST API JSON telemetry.
2. **Transform (`src/transformer.py`)**: Memory-efficient generator pipeline (`yield`) utilizing hash sets for $O(1)$ deduplication, `collections.deque` FIFO queues, and a LIFO validation error stack.
3. **Load (`src/loader.py`)**: Parameterized upserts into PostgreSQL (`countries`, `cities`, `weather_readings`, `weather_alerts`) and run telemetry logging in MySQL (`pipeline_runs`).
4. **Analyze & Report (`sql/analytics_queries.sql`, `src/reporter.py`)**: CTEs, window functions (`RANK`, `AVG OVER`), composite B-tree indexes, and automated JSON/CSV report exports.

## Setup & Execution
1. Create virtual environment: `python3 -m venv .venv && source .venv/bin/activate`
2. Install dependencies: `pip install -r requirements.txt`
3. Configure `.env` with PostgreSQL and MySQL credentials.
4. Initialize schemas: `psql -d enviropulse -f sql/postgres_schema.sql && mysql -u root < sql/mysql_audit.sql`
5. Run pipeline: `./scripts/run_pipeline.sh`