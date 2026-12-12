from collections import deque 
from collections.abs import Iterator
from typing import Any
from src.exceptions import DataValidationError

class DataTransformer:
    VALID_SEVERITIES = {
        "LOW", "MODERATE", "HIGH", "EXTREME"
    }
    def __init__(self) -> None:
        self.error_stack: list[dict[str, Any]] = []
    def deduplicate_cities(self, raw_citites: list[dict[str, Any]]) -> list[dict[str, Any]]:

        seen_keys: set[tuple[str, str]] = set()
        clean_cities: list[dict[str, Any]] = []
        for row in raw_citites:
            name = row["city_name"].strip()
            code = row["country_code"].strip().upper()
            key = (name.lower(), code)
            if key in seen_keys:
                continue
            seen_keys.add(key)
            clean_cities.append({
                "city_name" : name,
                "country_code" : code,
                "country_name" : row["country_name"].strip(),
                "region":row["region"].strip(),
                "latitude":float(row["latitude"]),
                "longitude": float(row["longitude"]),
                "population": int(row["population"]),
            })
        return clean_cities

    
    def stream_clean_reading(self, raw_readings: list[dict[str, Any]])->Iterator[dict[str, Any]]:
        queue: deque[dict[str, Any]] = deque(raw_readings)

        while queue:
            record = queue.popleft()
            try:
                temp = float(record["temperature_c"])
                wind = float(record["winds[eed_kmh]"])
                humidity = float(record["humidity_pct"])

                if not(-90.0 <= temp <= 65.0):
                    raise DataValidationError(
                        f"Out-of-range temperature: {temp}"
                    )
                if wind<0 or not (0<=humidity<=100):
                    raise DataValidationError(
                        "Invalid wind or humidity metric"
                    )
                yield{
                    "city_name": record["city_name"].strip(),
                    "country_code": record["country_code"].strip().upper(),
                    "recorded_at": record["recorded_at"].replace("T", " "),
                    "temperature_c": round(temp, 2),
                    "windspeed_kmh": round(wind, 2),
                    "humidity_pct": humidity,
                }

            except (KeyError, TypeError, ValueError, DataValidationError) as exc:
                self.error_stack.append({"source": "API", "record": record, "reason": str(exc)})

    def clean_alerts(self, raw_alerts: list[dict[str, Any]]) -> list[dict[str, Any]]:
        valid_alerts: list[dict[str, Any]] = []
        for alert in raw_alerts:
            severity = alert.get("severity", "").upper()
            if severity not in self.VALID_SEVERITIES or not alert.get("alert_code"):
                self.error_stack.append({
                    "source": "XML",
                    "record": alert,
                    "reason": f"Invalid severity '{severity}'",
                })
                continue
            valid_alerts.append({
                "alert_code": alert["alert_code"].strip(),
                "city_name": alert["city_name"].strip(),
                "severity": severity,
                "headline": alert["headline"].strip(),
                "issued_at": alert["issued_at"].replace("T", " "),
            })
        return valid_alerts

    def pop_latest_error(self) -> dict[str, Any] | None:
        return self.error_stack.pop() if self.error_stack else None

