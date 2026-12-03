ALTER TABLE users
    ADD COLUMN role text NOT NULL DEFAULT 'customer'
        CHECK (role IN ('customer', 'admin', 'super_admin')),
    ADD COLUMN recovery_digest text UNIQUE;
ALTER TABLE sessions ADD COLUMN admin_login boolean NOT NULL DEFAULT false;
