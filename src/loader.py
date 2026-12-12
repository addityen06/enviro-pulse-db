import os
from collections.abc import Iterable
from typing import Any
import mysql.connector
import psycopg2
from dotenv import load_dotenv

load_dotenv()


class DatabaseLoader:
    def __init__(self)-> None:

        self.pg_conn = psycopg2.connect(
            host=os.getenv("PG_HOST", "localhost"),
            port=os.getenv("PG_PORT", "5432"),
            dbname=os.getenv("PG_DB", "enviropulse"),
            user=os.getenv("PG_USER", "postgres"),
            password=os.getenv("PG_PASSWORD", ""),
        )

    def load_cities(self, cities: list[dict[str, Any]]) -> dict[str, int]:
        city_id_map: dict[str, int] = {}
        with self.pg_conn:
            with self.pg_conn.cursor() as cur:
                for c in cities:
                    cur.execute(
                        """
                        INSERT INTO countries (country_code, country_name, region)
                        VALUES (%s, %s, %s)
                        ON CONFLICT (country_code) DO UPDATE
                        SET country_name = EXCLUDED.country_name;
                        """,
                        (c["country_code"], c["country_name"], c["region"]),
                    )
                    cur.execute(
                        """
                        INSERT INTO cities (city_name, country_code, latitude, longitude, population)
                        VALUES (%s, %s, %s, %s, %s)
                        ON CONFLICT (city_name, country_code) DO UPDATE
                        SET population = EXCLUDED.population
                        RETURNING city_id;
                        """,
                        (c["city_name"], c["country_code"], c["latitude"], c["longitude"], c["population"]),
                    )
                    row = cur.fetchone()
                    if row:
                        city_id_map[c["city_name"]] = row[0]
        return city_id_map

    def load_readings(self, readings: Iterable[dict[str, Any]], city_map: dict[str, int]) -> int:
        loaded = 0
        with self.pg_conn:
            with self.pg_conn.cursor() as cur:
                for r in readings:
                    city_id = city_map.get(r["city_name"])
                    if not city_id:
                        continue
                    cur.execute(
                        """
                        INSERT INTO weather_readings (city_id, recorded_at, temperature_c, windspeed_kmh, humidity_pct)
                        VALUES (%s, %s, %s, %s, %s)
                        ON CONFLICT (city_id, recorded_at) DO NOTHING;
                        """,
                        (city_id, r["recorded_at"], r["temperature_c"], r["windspeed_kmh"], r["humidity_pct"]),
                    )
                    loaded += cur.rowcount
        return loaded
    

    def load_alerts(self, alerts: list[dict[str, Any]], city_map: dict[str, int]) -> int:
        loaded = 0
        with self.pg_conn:
            with self.pg_conn.cursor() as cur:
                for a in alerts:
                    city_id = city_map.get(a["city_name"])
                    if not city_id:
                        continue
                    cur.execute(
                        """
                        INSERT INTO weather_alerts (alert_code, city_id, severity, headline, issued_at)
                        VALUES (%s, %s, %s, %s, %s)
                        ON CONFLICT (alert_code) DO UPDATE
                        SET headline = EXCLUDED.headline, severity = EXCLUDED.severity;
                        """,
                        (a["alert_code"], city_id, a["severity"], a["headline"], a["issued_at"]),
                    )
                    loaded += 1
        return loaded

    def log_audit_mysql(self, extracted: int, loaded: int, rejected: int) -> None:
        conn = mysql.connector.connect(
            host=os.getenv("MYSQL_HOST", "localhost"),
            port=int(os.getenv("MYSQL_PORT", "3306")),
            database=os.getenv("MYSQL_DB", "enviropulse_audit"),
            user=os.getenv("MYSQL_USER", "root"),
            password=os.getenv("MYSQL_PASSWORD", ""),
        )
        try:
            cur = conn.cursor()
            cur.execute(
                """
                INSERT INTO pipeline_runs (records_extracted, records_loaded, records_rejected, status)
                VALUES (%s, %s, %s, %s)
                """,
                (extracted, loaded, rejected, "SUCCESS"),
            )
            conn.commit()
        finally:
            conn.close()

    def close(self) -> None:
        self.pg_conn.close()
    
