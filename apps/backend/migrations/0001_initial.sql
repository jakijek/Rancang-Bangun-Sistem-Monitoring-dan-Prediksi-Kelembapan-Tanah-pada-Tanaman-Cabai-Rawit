CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    display_name TEXT NOT NULL,
    is_active INTEGER NOT NULL CHECK (is_active IN (0, 1)),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE auth_sessions (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users (id) ON DELETE RESTRICT,
    token_hash TEXT NOT NULL UNIQUE,
    created_at TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    revoked_at TEXT
);
CREATE INDEX ix_auth_sessions_user ON auth_sessions (user_id);

CREATE TABLE login_limits (
    key TEXT PRIMARY KEY NOT NULL,
    attempts INTEGER NOT NULL CHECK (attempts > 0),
    resets_at TEXT NOT NULL
);
CREATE INDEX ix_login_limits_reset ON login_limits (resets_at);

CREATE TABLE plants (
    id INTEGER PRIMARY KEY,
    owner_id INTEGER NOT NULL REFERENCES users (id) ON DELETE RESTRICT,
    name TEXT NOT NULL,
    species TEXT NOT NULL,
    description TEXT,
    is_active INTEGER NOT NULL CHECK (is_active IN (0, 1)),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE (owner_id, id)
);
CREATE INDEX ix_plants_owner ON plants (owner_id, id);

CREATE TABLE devices (
    id INTEGER PRIMARY KEY,
    owner_id INTEGER NOT NULL REFERENCES users (id) ON DELETE RESTRICT,
    plant_id INTEGER NOT NULL,
    device_identifier TEXT NOT NULL UNIQUE,
    device_name TEXT NOT NULL,
    credential_hash TEXT UNIQUE,
    device_kind TEXT NOT NULL CHECK (device_kind IN ('VIRTUAL', 'PHYSICAL')),
    is_active INTEGER NOT NULL CHECK (is_active IN (0, 1)),
    last_seen_at TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (owner_id, plant_id) REFERENCES plants (owner_id, id) ON DELETE RESTRICT
);
CREATE INDEX ix_devices_owner ON devices (owner_id, id);
CREATE INDEX ix_devices_plant ON devices (plant_id, id);

CREATE TABLE sensor_readings (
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
        AND humidity_pct IS NOT NULL AND light_lux IS NOT NULL
        AND (source = 'SIMULASI' OR (soil_adc IS NOT NULL AND calibration_version IS NOT NULL))
    )),
    CHECK (source = 'SIMULASI' OR (session_id IS NULL AND scenario_id IS NULL)),
    UNIQUE (device_id, sample_id)
);
CREATE INDEX ix_readings_plant_time ON sensor_readings (plant_id, timestamp DESC, id DESC);
CREATE INDEX ix_readings_plant_received ON sensor_readings (plant_id, received_at DESC, id DESC);
CREATE INDEX ix_readings_plant_quality_time ON sensor_readings (plant_id, quality, timestamp DESC, id DESC);
CREATE INDEX ix_readings_device_time ON sensor_readings (device_id, timestamp DESC, id DESC);
