# GenieSage

A local development release of the multi-user personal dashboard.

## Local development with Netlify Database
Copy the example and edit the ignored .env file in the repository root. Set DATABASE_URL to the full connection URL supplied by Netlify Database, including its SSL parameters.

```sh
cp .env.example .env
# Edit .env before starting the services.
docker compose up --build
```

Open http://localhost:8080. FastAPI initializes its tables on startup, so use a development database whose role can create tables and indexes. Compose runs the frontend and API locally and connects the API to the supplied PostgreSQL database.

## Netlify frontend
Import this repository into Netlify and select the deployment branch. The root netlify.toml sets the frontend build directory, build command and publish directory. The React bundle calls /api on its own origin. The hosted dashboard needs an API route before account creation or journal operations will work. Database credentials belong in the API runtime environment. Keep them out of frontend build variables and Git.

## Architecture
- frontend/ contains React, Vite, the locally bundled Higgsfield journal cover, and Nginx. The browser accesses the backend through the same-origin /api path.
- backend/ contains FastAPI, PostgreSQL schema, authentication, and owner-scoped journal queries. The API sets a one-day HTTP-only session cookie. Expenses are stored in US cents.
- PostgreSQL is accessed through the backend DATABASE_URL. Only the frontend publishes a port on localhost.

## Scope
Account registration, login/logout, dated entries, daily totals, seven-day charts, and entry deletion. This version starts with a fresh PostgreSQL database. The earlier SQLite pilot remains a separate project. Managed login, recovery, goals, health provider sync, and public deployment are future releases.
