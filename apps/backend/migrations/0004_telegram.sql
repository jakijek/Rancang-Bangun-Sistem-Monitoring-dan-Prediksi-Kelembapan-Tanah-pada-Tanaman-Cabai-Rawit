ALTER TABLE watering_logs ADD COLUMN recorded_via TEXT NOT NULL DEFAULT 'WEB'
    CHECK (recorded_via IN ('WEB', 'TELEGRAM'));

CREATE TABLE telegram_bindings (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    bot_key TEXT NOT NULL,
    mode TEXT NOT NULL CHECK (mode IN ('SIMULATION','REAL')),
    telegram_user_id INTEGER NOT NULL CHECK (telegram_user_id BETWEEN 1 AND 4503599627370495),
    telegram_chat_id INTEGER NOT NULL CHECK (telegram_chat_id = telegram_user_id),
    telegram_username TEXT,
    linked_at TEXT NOT NULL,
    revoked_at TEXT,
    last_activity_at TEXT NOT NULL,
    notifications_enabled INTEGER NOT NULL DEFAULT 0 CHECK (notifications_enabled IN (0,1)),
    simulation_opt_in INTEGER NOT NULL DEFAULT 0 CHECK (simulation_opt_in IN (0,1)),
    activated_at TEXT
);
CREATE UNIQUE INDEX ux_tg_binding_account ON telegram_bindings(user_id) WHERE revoked_at IS NULL;
CREATE UNIQUE INDEX ux_tg_binding_identity ON telegram_bindings(telegram_user_id) WHERE revoked_at IS NULL;

CREATE TABLE telegram_link_tokens (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    bot_key TEXT NOT NULL,
    mode TEXT NOT NULL CHECK (mode IN ('SIMULATION','REAL')),
    token_hash TEXT NOT NULL UNIQUE,
    created_at TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    consumed_at TEXT,
    revoked_at TEXT
);
CREATE INDEX ix_tg_links_owner ON telegram_link_tokens(user_id, created_at);

CREATE TABLE telegram_update_receipts (
    bot_key TEXT NOT NULL,
    update_id INTEGER NOT NULL,
    processed_at TEXT NOT NULL,
    PRIMARY KEY (bot_key, update_id)
);
CREATE INDEX ix_tg_updates_time ON telegram_update_receipts(bot_key, processed_at);

CREATE TABLE telegram_actions (
    action_key TEXT PRIMARY KEY NOT NULL,
    binding_id INTEGER NOT NULL REFERENCES telegram_bindings(id),
    plant_id INTEGER REFERENCES plants(id),
    action_type TEXT NOT NULL CHECK (action_type IN ('WATER','UNLINK','ENABLE','DISABLE','OPT_IN','OPT_OUT')),
    expires_at TEXT NOT NULL,
    completed_at TEXT
);
CREATE INDEX ix_tg_actions_binding ON telegram_actions(binding_id, expires_at);

CREATE TABLE telegram_dispatches (
    id INTEGER PRIMARY KEY,
    outbox_id INTEGER UNIQUE REFERENCES delivery_outbox(id),
    binding_id INTEGER NOT NULL REFERENCES telegram_bindings(id),
    transport TEXT NOT NULL CHECK (transport IN ('mock','live')),
    state TEXT NOT NULL CHECK (state IN ('PENDING','CLAIMED','RETRY','DELIVERED','FAILED','DISABLED','UNCERTAIN')),
    attempts INTEGER NOT NULL CHECK (attempts >= 0),
    next_attempt_at TEXT,
    lease_until TEXT,
    claim_key TEXT,
    error_code TEXT,
    remote_message_id INTEGER,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    delivered_at TEXT
);
CREATE INDEX ix_tg_dispatch_due ON telegram_dispatches(transport,state,next_attempt_at);
CREATE INDEX ix_tg_dispatch_binding ON telegram_dispatches(binding_id,id DESC);

CREATE TABLE device_notification_state (
    device_id INTEGER PRIMARY KEY REFERENCES devices(id),
    plant_id INTEGER NOT NULL REFERENCES plants(id),
    state TEXT NOT NULL CHECK (state IN ('ONLINE','OFFLINE')),
    transition_count INTEGER NOT NULL CHECK (transition_count >= 0)
);
