import csv
import json
from datetime import datetime
from pathlib import Path
from psycopg2.extras import RealDictCursor


class ReportGenerator:
    def __init__(self, pg_conn, output_dir: Path) -> None:
        self.pg_conn = pg_conn
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate(self) -> tuple[Path, Path]:
        query = """
            SELECT
                ci.city_name,
                co.country_name,
                co.region,
                wr.temperature_c,
                wr.windspeed_kmh,
                wr.humidity_pct,
                COALESCE(wa.severity, 'NONE') AS active_alert_severity,
                wr.recorded_at::TEXT AS recorded_at
            FROM weather_readings wr
            JOIN cities ci ON wr.city_id = ci.city_id
            JOIN countries co ON ci.country_code = co.country_code
            LEFT JOIN weather_alerts wa ON ci.city_id = wa.city_id
            ORDER BY wr.temperature_c DESC;
        """
        with self.pg_conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(query)
            rows = [dict(r) for r in cur.fetchall()]

        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        json_path = self.output_dir / f"weather_summary_{stamp}.json"
        csv_path = self.output_dir / f"weather_summary_{stamp}.csv"

        with json_path.open("w", encoding="utf-8") as jf:
            json.dump({"generated_at": stamp, "total_records": len(rows), "data": rows}, jf, indent=2, default=str)

        if rows:
            with csv_path.open("w", encoding="utf-8", newline="") as cf:
                writer = csv.DictWriter(cf, fieldnames=list(rows[0].keys()))
                writer.writeheader()
                writer.writerows(rows)

        return json_path, csv_path