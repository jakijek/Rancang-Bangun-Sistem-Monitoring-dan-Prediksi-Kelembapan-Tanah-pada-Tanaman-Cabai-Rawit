CREATE TABLE predictions (
    id INTEGER PRIMARY KEY,
    plant_id INTEGER NOT NULL REFERENCES plants(id),
    device_id INTEGER NOT NULL REFERENCES devices(id),
    source_reading_id INTEGER NOT NULL REFERENCES sensor_readings(id),
    model_provider TEXT NOT NULL,
    provider_version TEXT NOT NULL,
    forecast_horizon_minutes INTEGER NOT NULL CHECK (forecast_horizon_minutes = 30),
    source_timestamp TEXT NOT NULL,
    target_timestamp TEXT NOT NULL,
    predicted_soil_moisture_pct REAL CHECK (predicted_soil_moisture_pct BETWEEN 0 AND 100),
    prediction_status TEXT NOT NULL CHECK (prediction_status IN ('AVAILABLE', 'UNAVAILABLE')),
    source TEXT NOT NULL CHECK (source IN ('SIMULASI', 'REAL')),
    generated_at TEXT NOT NULL,
    unavailable_reason TEXT,
    CHECK ((prediction_status = 'AVAILABLE' AND predicted_soil_moisture_pct IS NOT NULL AND unavailable_reason IS NULL)
        OR (prediction_status = 'UNAVAILABLE' AND predicted_soil_moisture_pct IS NULL AND unavailable_reason IS NOT NULL)),
    UNIQUE (source_reading_id, model_provider, provider_version, forecast_horizon_minutes)
);
CREATE INDEX ix_predictions_plant_time ON predictions(plant_id, source_timestamp DESC, id DESC);

CREATE TABLE prediction_jobs (
    reading_id INTEGER PRIMARY KEY REFERENCES sensor_readings(id),
    attempts INTEGER NOT NULL DEFAULT 0 CHECK (attempts >= 0),
    next_attempt_at TEXT NOT NULL,
    last_error TEXT
);
CREATE INDEX ix_prediction_jobs_due ON prediction_jobs(next_attempt_at, reading_id);

CREATE TABLE alert_episodes (
    id INTEGER PRIMARY KEY,
    plant_id INTEGER NOT NULL REFERENCES plants(id),
    parameter TEXT NOT NULL CHECK (parameter IN ('soil','temperature','humidity','light')),
    severity TEXT NOT NULL,
    opened_at TEXT NOT NULL,
    resolved_at TEXT,
    resolution_reason TEXT,
    source TEXT NOT NULL CHECK (source IN ('SIMULASI','REAL'))
);
CREATE UNIQUE INDEX ux_active_alert ON alert_episodes(plant_id, parameter) WHERE resolved_at IS NULL;

CREATE TABLE watering_logs (
    id INTEGER PRIMARY KEY,
    plant_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL REFERENCES users(id),
    occurred_at TEXT NOT NULL,
    recorded_at TEXT NOT NULL,
    volume_ml REAL CHECK (volume_ml > 0 AND volume_ml <= 10000),
    note TEXT CHECK (length(note) <= 200),
    idempotency_key TEXT NOT NULL,
    verification_status TEXT NOT NULL CHECK (verification_status IN ('PENDING','VERIFIED_RECOVERED','VERIFIED_STILL_LOW')),
    verification_after TEXT NOT NULL,
    initial_reading_id INTEGER REFERENCES sensor_readings(id),
    verified_reading_id INTEGER REFERENCES sensor_readings(id),
    verified_prediction_id INTEGER REFERENCES predictions(id),
    verified_at TEXT,
    verification_result TEXT,
    source TEXT NOT NULL CHECK (source IN ('SIMULASI','REAL')),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (user_id, plant_id) REFERENCES plants(owner_id, id),
    UNIQUE (plant_id, idempotency_key),
    CHECK ((verification_status = 'PENDING' AND verified_at IS NULL AND verified_reading_id IS NULL
        AND verified_prediction_id IS NULL AND verification_result IS NULL)
        OR (verification_status <> 'PENDING' AND verified_at IS NOT NULL AND verified_reading_id IS NOT NULL
        AND verified_prediction_id IS NOT NULL AND verification_result IS NOT NULL))
);
CREATE UNIQUE INDEX ux_pending_watering ON watering_logs(plant_id) WHERE verification_status = 'PENDING';
CREATE INDEX ix_watering_plant_time ON watering_logs(plant_id, recorded_at DESC, id DESC);

CREATE TABLE notification_events (
    id INTEGER PRIMARY KEY,
    event_key TEXT NOT NULL UNIQUE,
    episode_id INTEGER REFERENCES alert_episodes(id),
    plant_id INTEGER NOT NULL REFERENCES plants(id),
    device_id INTEGER REFERENCES devices(id),
    watering_id INTEGER REFERENCES watering_logs(id),
    parameter TEXT NOT NULL,
    event_type TEXT NOT NULL,
    severity TEXT NOT NULL,
    current_value REAL,
    predicted_value REAL,
    threshold_snapshot TEXT NOT NULL,
    config_version INTEGER NOT NULL CHECK (config_version >= 1),
    reading_id INTEGER REFERENCES sensor_readings(id),
    prediction_id INTEGER REFERENCES predictions(id),
    message TEXT NOT NULL,
    source TEXT NOT NULL CHECK (source IN ('SIMULASI','REAL')),
    created_at TEXT NOT NULL,
    resolved_at TEXT,
    resolution_reason TEXT
);
CREATE INDEX ix_notifications_plant ON notification_events(plant_id, id DESC);

CREATE TABLE delivery_preferences (
    plant_id INTEGER PRIMARY KEY REFERENCES plants(id),
    telegram_enabled INTEGER NOT NULL CHECK (telegram_enabled IN (0,1)),
    android_push_enabled INTEGER NOT NULL CHECK (android_push_enabled IN (0,1))
);

CREATE TABLE delivery_outbox (
    id INTEGER PRIMARY KEY,
    event_id INTEGER NOT NULL REFERENCES notification_events(id),
    channel TEXT NOT NULL CHECK (channel IN ('TELEGRAM','ANDROID_PUSH')),
    recipient_reference INTEGER NOT NULL REFERENCES users(id),
    delivery_status TEXT NOT NULL CHECK (delivery_status IN ('PENDING','RETRY','DELIVERED','FAILED','DISABLED')),
    delivery_scope TEXT NOT NULL CHECK (delivery_scope IN ('SIMULATION_ONLY','UNBOUND_REAL')),
    attempts INTEGER NOT NULL DEFAULT 0 CHECK (attempts >= 0),
    next_attempt_at TEXT,
    last_error TEXT,
    external_message_id TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    delivered_at TEXT,
    UNIQUE (event_id, channel, recipient_reference)
);
CREATE INDEX ix_outbox_status ON delivery_outbox(delivery_status, next_attempt_at);
