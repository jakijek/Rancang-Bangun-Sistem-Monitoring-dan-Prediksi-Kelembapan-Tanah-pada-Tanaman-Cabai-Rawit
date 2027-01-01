CREATE TABLE mobile_installations (
    id INTEGER PRIMARY KEY,
    owner_id INTEGER NOT NULL REFERENCES users(id),
    session_id INTEGER NOT NULL REFERENCES auth_sessions(id),
    installation_id TEXT NOT NULL,
    push_token TEXT NOT NULL,
    mode TEXT NOT NULL CHECK (mode IN ('SIMULATION','REAL')),
    enabled INTEGER NOT NULL CHECK (enabled IN (0,1)),
    simulation_opt_in INTEGER NOT NULL CHECK (simulation_opt_in IN (0,1)),
    activation_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    revoked_at TEXT,
    UNIQUE(owner_id, installation_id)
);
CREATE UNIQUE INDEX ux_mobile_active_token ON mobile_installations(push_token) WHERE revoked_at IS NULL;
CREATE INDEX ix_mobile_owner ON mobile_installations(owner_id, enabled);

CREATE TABLE mobile_watering (
    watering_id INTEGER PRIMARY KEY REFERENCES watering_logs(id)
);

CREATE TABLE mobile_notification_read (
    user_id INTEGER NOT NULL REFERENCES users(id),
    event_id INTEGER NOT NULL REFERENCES notification_events(id),
    read_at TEXT NOT NULL,
    PRIMARY KEY (user_id, event_id)
);

CREATE TABLE android_dispatches (
    id INTEGER PRIMARY KEY,
    outbox_id INTEGER NOT NULL REFERENCES delivery_outbox(id),
    installation_id INTEGER NOT NULL REFERENCES mobile_installations(id),
    activation_at TEXT NOT NULL,
    transport TEXT NOT NULL CHECK (transport IN ('mock','expo')),
    state TEXT NOT NULL CHECK (state IN ('PENDING','RETRY','CLAIMED','ACCEPTED','RECEIPT_CHECK','PROVIDER_OK',
                                       'DISABLED','FAILED','UNCERTAIN')),
    attempts INTEGER NOT NULL DEFAULT 0,
    receipt_checks INTEGER NOT NULL DEFAULT 0,
    due_at TEXT,
    lease_until TEXT,
    claim_key TEXT,
    ticket_id TEXT,
    error_code TEXT,
    updated_at TEXT NOT NULL,
    UNIQUE (outbox_id, installation_id)
);
CREATE INDEX ix_android_dispatch_due ON android_dispatches(transport,state,due_at);
