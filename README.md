# GenieSage

A local development release of the multi-user personal dashboard.

## Start
Install Docker with Compose. From the Daybook directory, generate a development database password once:
```sh
python3 -c "import secrets; print('DB_PASSWORD='+secrets.token_hex(24))" > .env
docker compose up --build
```
Open http://localhost:8080 and choose Create an account. Keep .env with your checkout for subsequent runs. Use docker compose down to stop the stack. The database uses a named volume.

## Architecture
- frontend/ contains React, Vite, the locally bundled Higgsfield journal cover, and Nginx. The browser accesses the backend through the same-origin /api path.
- backend/ contains FastAPI, PostgreSQL schema, authentication, and owner-scoped journal queries. The API sets a one-day HTTP-only session cookie. Expenses are stored in US cents.
- PostgreSQL runs as a separate Compose service. Only the frontend publishes a port on localhost.

## Scope
Account registration, login/logout, dated entries, daily totals, seven-day charts, and entry deletion. This version starts with a fresh PostgreSQL database. The earlier SQLite pilot remains a separate project. Managed login, recovery, goals, health provider sync, and public deployment are future releases.
