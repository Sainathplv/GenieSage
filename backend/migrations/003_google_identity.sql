ALTER TABLE users
    ADD COLUMN google_subject text UNIQUE,
    ALTER COLUMN salt DROP NOT NULL,
    ALTER COLUMN digest DROP NOT NULL,
    ADD CONSTRAINT users_login_method CHECK (
        (salt IS NOT NULL AND digest IS NOT NULL) OR
        (salt IS NULL AND digest IS NULL AND google_subject IS NOT NULL)
    );
