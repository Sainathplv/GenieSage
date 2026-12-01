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

## Deploy FastAPI and React
1. Create a Render Blueprint from this repository. Select the branch containing this configuration (currently feature/daybook-foundation). The root render.yaml defines a Docker web service for backend/. When prompted, set DATABASE_URL to the full Netlify PostgreSQL URL, including its SSL options. HTTPS_ONLY is already enabled for hosted sessions.
2. Copy the actual HTTPS origin assigned to the service. Visit its /health endpoint and confirm it returns {"status":"ok"}. The API initializes its schema before it starts serving requests.
3. Import the same repository and branch into Netlify. Set API_ORIGIN in the frontend site's build environment to the API's HTTPS origin, with no path. Trigger a new deploy after changing this value. The build generates a same-origin /api/* proxy rule and publishes frontend/dist. Keep DATABASE_URL exclusively in the backend environment.
4. Open the Netlify site and check /api/health. Create an account, save an entry, reload the page and sign out to verify the proxied session cookie. Use separate backend and database environments for previews that need isolated data.

Any Python container host with a public HTTPS origin can serve the included backend Dockerfile. Set DATABASE_URL and HTTPS_ONLY=1 there, then point Netlify's API_ORIGIN at that host.

## Architecture
- frontend/ contains React, Vite, the locally bundled Higgsfield journal cover, and Nginx. The browser accesses the backend through the same-origin /api path.
- backend/ contains FastAPI, PostgreSQL schema, authentication, and owner-scoped journal queries. The API sets a one-day HTTP-only session cookie. Expenses are stored in US cents.
- PostgreSQL is accessed through the backend DATABASE_URL. Only the frontend publishes a port on localhost.

## Scope
Account registration, login/logout, dated entries, daily totals, seven-day charts, and entry deletion. This version starts with a fresh PostgreSQL database. The earlier SQLite pilot remains a separate project. Managed login, recovery, goals, health provider sync, and public deployment are future releases.
