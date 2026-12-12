from pathlib import Path
from src.extractors import CSVCityExtractor, WeatherAPIExtractor, XMLAlertExtractor
from src.loader import DatabaseLoader
from src.reporter import ReportGenerator
from src.transformer import DataTransformer


def run() -> None:
    cities_raw = CSVCityExtractor(Path("data/cities.csv")).extract()
    transformer = DataTransformer()
    clean_cities = transformer.deduplicate_cities(cities_raw)

    readings_raw = WeatherAPIExtractor(clean_cities).extract()
    alerts_raw = XMLAlertExtractor(Path("data/alerts_feed.xml")).extract()

    clean_readings_stream = transformer.stream_clean_readings(readings_raw)
    clean_alerts = transformer.clean_alerts(alerts_raw)

    loader = DatabaseLoader()
    try:
        city_map = loader.load_cities(clean_cities)
        readings_loaded = loader.load_readings(clean_readings_stream, city_map)
        alerts_loaded = loader.load_alerts(clean_alerts, city_map)

        total_extracted = len(cities_raw) + len(readings_raw) + len(alerts_raw)
        total_loaded = len(clean_cities) + readings_loaded + alerts_loaded
        total_rejected = len(transformer.error_stack)

        loader.log_audit_mysql(total_extracted, total_loaded, total_rejected)

        reporter = ReportGenerator(loader.pg_conn, Path("reports"))
        json_report, csv_report = reporter.generate()

        print(f"Loaded: {total_loaded} | Rejected: {total_rejected}")
        print(f"Latest validation error: {transformer.pop_latest_error()}")
        print(f"Reports exported: {json_report} and {csv_report}")
    finally:
        loader.close()


if __name__ == "__main__":
    run()