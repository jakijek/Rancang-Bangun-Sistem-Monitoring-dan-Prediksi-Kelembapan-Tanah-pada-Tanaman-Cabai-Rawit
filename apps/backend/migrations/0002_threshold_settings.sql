CREATE TABLE threshold_settings (
    id INTEGER PRIMARY KEY,
    plant_id INTEGER NOT NULL UNIQUE REFERENCES plants(id),
    soil_min_pct INTEGER NOT NULL DEFAULT 30 CHECK (typeof(soil_min_pct) = 'integer' AND soil_min_pct BETWEEN 1 AND 99),
    temperature_min_c REAL NOT NULL DEFAULT 20 CHECK (temperature_min_c BETWEEN -20 AND 80),
    temperature_max_c REAL NOT NULL DEFAULT 35 CHECK (temperature_max_c BETWEEN -20 AND 80),
    temperature_enabled INTEGER NOT NULL DEFAULT 1 CHECK (temperature_enabled IN (0, 1)),
    humidity_min_pct REAL NOT NULL DEFAULT 50 CHECK (humidity_min_pct BETWEEN 0 AND 100),
    humidity_max_pct REAL NOT NULL DEFAULT 85 CHECK (humidity_max_pct BETWEEN 0 AND 100),
    humidity_enabled INTEGER NOT NULL DEFAULT 1 CHECK (humidity_enabled IN (0, 1)),
    light_min_lux REAL NOT NULL DEFAULT 0 CHECK (light_min_lux BETWEEN 0 AND 65535),
    light_max_lux REAL NOT NULL DEFAULT 30000 CHECK (light_max_lux BETWEEN 0 AND 65535),
    light_enabled INTEGER NOT NULL DEFAULT 0 CHECK (light_enabled IN (0, 1)),
    config_version INTEGER NOT NULL DEFAULT 1 CHECK (typeof(config_version) = 'integer' AND config_version >= 1),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    CHECK (temperature_min_c < temperature_max_c),
    CHECK (humidity_min_pct < humidity_max_pct),
    CHECK (light_min_lux < light_max_lux)
);

INSERT INTO threshold_settings (plant_id, created_at, updated_at)
SELECT id, strftime('%Y-%m-%dT%H:%M:%fZ', 'now'), strftime('%Y-%m-%dT%H:%M:%fZ', 'now')
FROM plants;

CREATE TRIGGER init_plant_thresholds AFTER INSERT ON plants
BEGIN
    INSERT INTO threshold_settings (plant_id, created_at, updated_at)
    VALUES (NEW.id, NEW.created_at, NEW.created_at);
END;
