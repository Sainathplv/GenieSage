CREATE TABLE IF NOT EXISTS users (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 name text NOT NULL UNIQUE, salt bytea NOT NULL, digest bytea NOT NULL
);
CREATE TABLE IF NOT EXISTS sessions (
 token text PRIMARY KEY, uid bigint NOT NULL REFERENCES users ON DELETE CASCADE, expires bigint NOT NULL
);
CREATE TABLE IF NOT EXISTS entries (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 owner bigint NOT NULL REFERENCES users ON DELETE CASCADE,
 day date NOT NULL, kind text NOT NULL, note text NOT NULL, amount integer NOT NULL CHECK(amount>0)
);
CREATE INDEX IF NOT EXISTS entries_owner_day ON entries(owner,day);
