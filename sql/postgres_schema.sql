CREATE TABLE IF NOT EXISTS countries(
    country_code CHAR(2) PRIMARY KEY,
    country_name VARCHAR(100) NOT NULL UNIQUE,
    region VARCHAR(50) NOT NULL
);


CREATE TABLE IF NOT EXISTS cities (
    city_id SERIAL PRIMARY KEY,
    city_name VARCHAR(100) NOT NULL,
    country_code CHAR(2) NOT NULL REFERENCES countries(country_code) ON DELETE RESTRICT,
    latitude DECIMAL(8, 5) NOT NULL CHECK (latitude BETWEEN -90 AND 90),
    longitude DECIMAL(8, 5) NOT NULL CHECK (longitude BETWEEN -180 AND 180),
    population INTEGER CHECK (population >= 0),
    UNIQUE (city_name, country_code)
);


CREATE TABLE IF NOT EXISTS weather_readings (
    reading_id SERIAL PRIMARY KEY,
    city_id INTEGER NOT NULL REFERENCES cities(city_id) ON DELETE CASCADE,
    recorded_at TIMESTAMP NOT NULL,
    temperature_c NUMERIC(5, 2) NOT NULL CHECK (temperature_c BETWEEN -90 AND 65),
    windspeed_kmh NUMERIC(6, 2) NOT NULL CHECK (windspeed_kmh >= 0),
    humidity_pct INTEGER CHECK (humidity_pct BETWEEN 0 AND 100),
    UNIQUE (city_id, recorded_at)
);


CREATE TABLE IF NOT EXISTS weather_alerts (
    alert_code VARCHAR(30) PRIMARY KEY,
    city_id INTEGER NOT NULL REFERENCES cities(city_id) ON DELETE CASCADE,
    severity VARCHAR(20) NOT NULL CHECK (severity IN ('LOW', 'MODERATE', 'HIGH', 'EXTREME')),
    headline TEXT NOT NULL,
    issued_at TIMESTAMP NOT NULL
);