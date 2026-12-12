#modular OOP extractors
import csv
import xml.etree.ElementTree as ET
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any
import requests
from src.exceptions import ExtractionError



class BaseExtractor(ABC):
    @abstractmethod 
    def extract(self) -> list[dict[str, Any]]:
        raise NotImplementedError

    
class CSVCityExtractor(BaseExtractor):
    def __init__(self, filepath: Path) -> None:
        self.filepath = filepath
    def extract(self) -> list[dict[str, Any]]:
        if not self.filepath.exists():
            raise ExtractionError(
                f"CSV file not found: {self.filepath}"
            )
        with self.filepath.open("r", encoding="utf-8", newline ="") as f:
            return list(csv.DictReader(f))


class WeatherAPIExtractor(BaseExtractor):
    BASE_URL = "https://api.open-meteo.com/v1/forecast"


    def __init__(self, cities: list[dict[str, Any]]) -> None:
        self.cities = cities

    def extract(self) -> list[dict[str, Any]]:
        readings: list[dict[str, Any]] = []
        for city in self.cities:
            params = {
                "latitude" : city["latitude"],
                "longitude" : city["longitude"],
                "current" : "temperature_2m, wind_speed_10m, relative_humidity_2m",
            }
            try:
                response = requests.get(self.BASE_URL, params = params, timeout=10)
                response.raise_for_status()
                payload = response.json()
                current = payload.get("current", {})
                readings.append({
                    "city_name": city["city_name"],
                    "country_code": city["country_code"],
                    "recorded_at": current.get("time"),
                    "temperature_c": current.get("temperature_2m"),
                    "windspeed_kmh": current.get("wind_speed_10m"),
                    "humidity_pct": current.get("relative_humidity_2m"),
                })
            except requests.RequestException as exc:
                raise ExtractionError(
                    f"API request failed for {city['city_name']}: {exc}"
                )from exc
        return readings

    
class XMLAlertExtractor(BaseExtractor):
    def __init__(self, filepath: Path) -> None:
        self.filepath = filepath

    def extract(self) -> list[dict[str, Any]]:
        if not self.filepath.exists():
            raise ExtractionError(f"XML file not found: {self.filepath}")
        try:
            tree = ET.parse(self.filepath)
            root = tree.getroot()
        except ET.ParseError as exc:
            raise ExtractionError(f"Malformed XML in {self.filepath}: {exc}") from exc

        alerts: list[dict[str, Any]] = []
        for elem in root.findall("alert"):
            alerts.append({
                "alert_code": elem.attrib.get("code", ""),
                "severity": elem.attrib.get("severity", ""),
                "city_name": elem.findtext("city", default="").strip(),
                "headline": elem.findtext("headline", default="").strip(),
                "issued_at": elem.findtext("issued_at", default="").strip(),
            })
        return alerts