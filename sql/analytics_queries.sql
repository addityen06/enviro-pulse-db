CREATE INDEX IF NOT EXISTS idx_readings_city_time ON weather_readings (city_id, recorded_at DESC);
CREATE INDEX IF NOT EXISTS idx_alerts_city_id ON weather_alerts (city_id);


SELECT
    co.region,
    COUNT(DISTINCT ci.city_id) AS tracked_cities,
    ROUND(AVG(wr.temperature_c), 2) AS avg_temp_c,
    MAX(wr.windspeed_kmh) AS peak_wind_kmh
FROM weather_readings wr
INNER JOIN cities ci ON wr.city_id = ci.city_id
INNER JOIN countries co ON ci.country_code = co.country_code
WHERE wr.temperature_c > -50
GROUP BY co.region
ORDER BY avg_temp_c DESC;


SELECT
    ci.city_name,
    wr.temperature_c
FROM weather_readings wr
JOIN cities ci ON wr.city_id = ci.city_id
WHERE wr.temperature_c > (
    SELECT AVG(temperature_c) FROM weather_readings
);


WITH latest_city_metrics AS (
    SELECT
        ci.city_name,
        co.region,
        wr.temperature_c,
        wr.humidity_pct,
        ROW_NUMBER() OVER (PARTITION BY ci.city_id ORDER BY wr.recorded_at DESC) AS rn
    FROM weather_readings wr
    JOIN cities ci ON wr.city_id = ci.city_id
    JOIN countries co ON ci.country_code = co.country_code
)
SELECT
    city_name,
    region,
    temperature_c,
    ROUND(AVG(temperature_c) OVER (PARTITION BY region), 2) AS region_avg_temp,
    RANK() OVER (ORDER BY temperature_c DESC) AS global_heat_rank
FROM latest_city_metrics
WHERE rn = 1;


EXPLAIN ANALYZE
SELECT * FROM weather_readings
WHERE city_id = 1
ORDER BY recorded_at DESC;