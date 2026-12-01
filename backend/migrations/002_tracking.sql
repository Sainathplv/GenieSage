CREATE TABLE user_preferences (
    user_id bigint PRIMARY KEY REFERENCES users ON DELETE CASCADE,
    timezone text NOT NULL DEFAULT 'UTC',
    currency char(3) NOT NULL DEFAULT 'USD',
    dashboard_modules text[] NOT NULL DEFAULT ARRAY['learning','nutrition','sleep','expenses']
);

CREATE TABLE goals (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    owner bigint NOT NULL REFERENCES users ON DELETE CASCADE,
    title text NOT NULL,
    metric text NOT NULL,
    target numeric NOT NULL CHECK (target > 0),
    period text NOT NULL CHECK (period IN ('daily','weekly','monthly')),
    starts_on date NOT NULL,
    ends_on date CHECK (ends_on >= starts_on)
);
CREATE INDEX goals_owner ON goals(owner);

CREATE TABLE connections (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    owner bigint NOT NULL REFERENCES users ON DELETE CASCADE,
    provider text NOT NULL,
    external_account text NOT NULL,
    scopes text[] NOT NULL DEFAULT '{}',
    authorized_at timestamptz NOT NULL DEFAULT now(),
    disconnected_at timestamptz,
    last_sync_at timestamptz,
    sync_cursor text,
    UNIQUE(owner,provider,external_account),
    UNIQUE(owner,id)
);

-- A source record can be received many times, including corrections.
CREATE TABLE imported_records (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    owner bigint NOT NULL,
    connection_id bigint NOT NULL,
    record_type text NOT NULL,
    external_id text NOT NULL,
    occurred_at timestamptz NOT NULL,
    synced_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE(connection_id,record_type,external_id),
    UNIQUE(owner,id),
    FOREIGN KEY(owner,connection_id) REFERENCES connections(owner,id) ON DELETE CASCADE
);

CREATE TABLE health_measurements (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    owner bigint NOT NULL REFERENCES users ON DELETE CASCADE,
    source_id bigint,
    metric text NOT NULL,
    unit text NOT NULL,
    value numeric NOT NULL,
    started_at timestamptz NOT NULL,
    ended_at timestamptz CHECK (ended_at >= started_at),
    UNIQUE(source_id,metric,started_at),
    FOREIGN KEY(owner,source_id) REFERENCES imported_records(owner,id) ON DELETE CASCADE
);
CREATE INDEX health_owner_time ON health_measurements(owner,started_at);

ALTER TABLE entries ADD UNIQUE(owner,id);
CREATE TABLE purchases (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    owner bigint NOT NULL REFERENCES users ON DELETE CASCADE,
    merchant text NOT NULL,
    purchased_on date NOT NULL,
    amount_minor bigint NOT NULL CHECK(amount_minor >= 0),
    currency char(3) NOT NULL,
    return_by date,
    expense_entry_id bigint,
    source_id bigint,
    UNIQUE(owner,source_id),
    FOREIGN KEY(owner,expense_entry_id) REFERENCES entries(owner,id) ON DELETE SET NULL (expense_entry_id),
    FOREIGN KEY(owner,source_id) REFERENCES imported_records(owner,id) ON DELETE SET NULL (source_id)
);
CREATE INDEX purchases_owner_day ON purchases(owner,purchased_on);

CREATE TABLE reminders (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    owner bigint NOT NULL REFERENCES users ON DELETE CASCADE,
    title text NOT NULL,
    due_at timestamptz NOT NULL,
    completed_at timestamptz
);
CREATE INDEX reminders_due ON reminders(owner,due_at) WHERE completed_at IS NULL;

CREATE TABLE watchlist (
    owner bigint NOT NULL REFERENCES users ON DELETE CASCADE,
    exchange text NOT NULL,
    symbol text NOT NULL,
    PRIMARY KEY(owner,exchange,symbol)
);
CREATE TABLE investment_activity (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    owner bigint NOT NULL REFERENCES users ON DELETE CASCADE,
    source_id bigint,
    activity_date date NOT NULL,
    activity_type text NOT NULL,
    symbol text,
    quantity numeric,
    cash_amount numeric,
    currency char(3) NOT NULL,
    UNIQUE(owner,source_id),
    FOREIGN KEY(owner,source_id) REFERENCES imported_records(owner,id) ON DELETE SET NULL (source_id)
);
CREATE INDEX investment_owner_date ON investment_activity(owner,activity_date);

CREATE TABLE news_articles (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    url text NOT NULL UNIQUE,
    title text NOT NULL,
    publisher text NOT NULL,
    published_at timestamptz NOT NULL,
    topics text[] NOT NULL DEFAULT '{}'
);
CREATE TABLE saved_articles (
    owner bigint NOT NULL REFERENCES users ON DELETE CASCADE,
    article_id bigint NOT NULL REFERENCES news_articles ON DELETE CASCADE,
    saved_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY(owner,article_id)
);
CREATE TABLE news_interests (
    owner bigint NOT NULL REFERENCES users ON DELETE CASCADE,
    topic text NOT NULL,
    PRIMARY KEY(owner,topic)
);
