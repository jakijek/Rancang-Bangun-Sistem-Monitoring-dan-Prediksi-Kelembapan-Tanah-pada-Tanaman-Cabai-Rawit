-- Rebuild the readings table with its original identifiers and lux history.
CREATE TABLE sensor_readings_07a (
    id INTEGER PRIMARY KEY,
    sample_id TEXT NOT NULL,
    device_id INTEGER NOT NULL REFERENCES devices (id) ON DELETE RESTRICT,
    device_identifier TEXT NOT NULL,
    plant_id INTEGER NOT NULL REFERENCES plants (id) ON DELETE RESTRICT,
    timestamp TEXT NOT NULL,
    received_at TEXT NOT NULL,
    soil_adc INTEGER CHECK (soil_adc BETWEEN 0 AND 4095),
    soil_moisture_pct REAL CHECK (soil_moisture_pct BETWEEN 0 AND 100),
    temperature_c REAL CHECK (temperature_c BETWEEN -40 AND 125),
    humidity_pct REAL CHECK (humidity_pct BETWEEN 0 AND 100),
    light_lux REAL CHECK (light_lux >= 0),
    quality TEXT NOT NULL CHECK (quality IN ('VALID', 'INVALID')),
    source TEXT NOT NULL CHECK (source IN ('SIMULASI', 'REAL')),
    calibration_version TEXT,
    session_id TEXT,
    scenario_id TEXT,
    payload_hash TEXT NOT NULL,
    created_at TEXT NOT NULL,
    CHECK (quality = 'INVALID' OR (
        soil_moisture_pct IS NOT NULL AND temperature_c IS NOT NULL
        AND humidity_pct IS NOT NULL
        AND (source = 'SIMULASI' OR (soil_adc IS NOT NULL AND calibration_version IS NOT NULL))
    )),
    CHECK (source = 'SIMULASI' OR (session_id IS NULL AND scenario_id IS NULL)),
    UNIQUE (device_id, sample_id)
);
INSERT INTO sensor_readings_07a SELECT * FROM sensor_readings;
DROP TABLE sensor_readings;
ALTER TABLE sensor_readings_07a RENAME TO sensor_readings;
CREATE INDEX ix_readings_plant_time ON sensor_readings (plant_id, timestamp DESC, id DESC);
CREATE INDEX ix_readings_plant_received ON sensor_readings (plant_id, received_at DESC, id DESC);
CREATE INDEX ix_readings_plant_quality_time ON sensor_readings (plant_id, quality, timestamp DESC, id DESC);
CREATE INDEX ix_readings_device_time ON sensor_readings (device_id, timestamp DESC, id DESC);

-- Retire light from current processing without emitting a physical recovery.
UPDATE alert_episodes
SET resolved_at=strftime('%Y-%m-%dT%H:%M:%fZ', 'now'), resolution_reason='PARAMETER_RETIRED'
WHERE parameter='light' AND resolved_at IS NULL;
UPDATE delivery_outbox SET delivery_status='DISABLED'
WHERE delivery_status IN ('PENDING','RETRY') AND event_id IN (
    SELECT id FROM notification_events WHERE parameter='light'
);
