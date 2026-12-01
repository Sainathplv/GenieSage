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

## Local development in two terminals
Use Python 3.10 or newer, Node.js supported by Vite, and a PostgreSQL 15+ development database. Create a root `.env` as described above; the backend applies migrations to that database on startup.

From the repository root, set up the Python environment (if you already have `.venv311`, reuse it):

```sh
python3.11 -m venv .venv311
.venv311/bin/python -m pip install -r backend/requirements.txt
npm --prefix frontend ci
```

In the first terminal, from the repository root, load your trusted `.env` and start the API:

```sh
set -a
source .env
set +a
cd backend
../.venv311/bin/python -m uvicorn app:app --reload --host 127.0.0.1 --port 8000
```

In a second terminal, from the repository root, start the frontend:

```sh
cd frontend
npm run dev -- --host 127.0.0.1 --port 5173 --strictPort
```

Open http://127.0.0.1:5173 and check http://127.0.0.1:5173/api/health for `{"status":"ok"}`. Vite proxies `/api` requests to `http://127.0.0.1:8000`, so browser requests are same-origin and no CORS configuration is needed. Stop each server with Ctrl+C. For Google sign-in, add `http://127.0.0.1:5173` to the OAuth client's authorized JavaScript origins.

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

## Database lifecycle
FastAPI applies backend/migrations/schema.sql (the original baseline) and then the ordered SQL files in backend/migrations/ before accepting requests. The same operation can be run explicitly with `python database.py` from backend/ with DATABASE_URL set. Use PostgreSQL 15 or newer. The database and login must already exist, and the role must be able to create and alter objects in the application schema.

schema_migrations records completed files. A transaction and advisory lock protect concurrent starts and partial failures. Preserve applied files and add a new numbered migration for each change. Existing accounts, sessions and journal entries are adopted in place. Pydantic request and response shapes for current tracker operations live in backend/schemas/.

Future-module tables cover dashboard preferences, goals, connection consent and sync cursors, imported record identities, health measurements, purchases, reminders, investment activity, watchlists, news interests and saved articles. Learning, food, protein, sleep and expense logs continue to use entries. Daily and weekly totals are computed from the logs. These migrations provision storage; connector jobs and future-module API routes are separate release work.

Controllers in backend/controllers/ handle HTTP routes. Models in backend/models/ own persistence queries. React provides the views. Add numbered SQL files in backend/migrations/ for table creation and changes.

## Sign-in methods
Choose **Create an account** on the welcome screen to register a username and password (12 or more characters). The backend stores a salted password hash. Existing users can sign in, open **Link Google account**, and choose their Google identity to keep their journal.

For Google sign-in, create a Google OAuth client of type Web application. Add the exact frontend origins (for example the Netlify production origin and http://localhost:8080 for Compose) as authorized JavaScript origins. Set GOOGLE_CLIENT_ID on the FastAPI service and redeploy it. Local Compose must pass GOOGLE_CLIENT_ID to the backend. Google sign-in creates a private journal on first use; the verified Google subject identifies returning users. Sign-in requests no Gmail access. Password recovery is a separate feature.

## Password recovery and staff access
Password users can open **Set up password recovery** in their journal, confirm their current password, and save the single-use recovery code privately. Generating another code replaces the first. **Forgot password?** accepts the username, saved code and new password. Resetting revokes active sessions. Set up recovery before losing access. Google-only accounts use Google recovery.

From the trusted backend environment, verify the owner of the existing password account and run `python promote_admin.py 1 sainathadmin` from backend/ (or /app in the running backend container). This requires DATABASE_URL and invalidates that user's existing sessions. Open /admin on the frontend to sign in. Only a super-admin can create additional staff accounts, which receive the admin role. Customer signup always creates a customer.
