# CLAUDE.md

## Project

Minimal Flask CRUD journal (CS50x final project). Plain `sqlite3` with no ORM, Jinja templates styled with Bootstrap 5.3 loaded from the jsDelivr CDN. Deployed with Kamal 2 on the Pantheon VPS at `diario.florescaceres.cl` (the old PythonAnywhere copy is down); see the Pantheon ficha. Public on purpose: no login.

## Commands

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
flask init-db      # runs schema.sql, which DROPs and recreates `entries`: wipes all data
flask run          # http://127.0.0.1:5000 (Flask auto-discovers app.py); or `python app.py` for debug mode
```

```bash
.venv/bin/python -m unittest test_app   # tests
sg docker -c "kamal deploy"              # deploy (secrets come from ~/.config/diario and ~/.config/pantheon)
```

No linter config and no build step.

## Architecture

- `app.py` builds a module-level `app` (no app factory). `SECRET_KEY` comes from the env (falls back to `'dev'` locally) and the database is `journal.db` under `app.instance_path`: `instance/` locally (gitignored), `JOURNAL_INSTANCE_PATH=/data` in the container, a volume on the VPS. On import, `ensure_schema()` creates the table only if it's missing. `/` redirects to `entries.home`; `/up` is the healthcheck.
- `db.py` follows the Flask tutorial pattern: `get_db()` caches one connection per request on `g` (`sqlite3.Row` rows, `PARSE_DECLTYPES`), `close_db` runs on app-context teardown, and `init_app()` registers the `init-db` CLI command. A custom converter turns `timestamp` columns into `datetime`, so `created_at` arrives in templates as a `datetime`.
- `entries.py` holds the `entries` blueprint (`url_prefix='/entries'`) with every CRUD route: `/`, `/add`, `/edit/<id>`, `/delete/<id>`. Each route handles GET (render form) and POST (write, then redirect to `entries.home`) in one function. Templates in `templates/` extend `base.html`.
- `schema.sql` is the only schema definition: a single `entries` table. `tags` is a free-text column, not a separate table. There are no migrations, so a schema change means editing `schema.sql` and re-running `init-db` (destructive).

## Gotchas

- `delete()` calls `.close()` on the `g.db` connection by hand, unlike the other routes. Any `get_db()` call later in that request would use a closed connection.
- The README mentions a `wsgi.py` for PythonAnywhere, but it isn't in the repo: it lives only on the server.
- There's no CSRF protection, no auth and no form validation: missing form fields raise `KeyError` (400).
- Production data lives in `/home/deploy/diario-data/journal.db` on the VPS; never run `flask init-db` against it. The `backup` accessory (`bin/backup.sh`) uploads a daily `.backup` snapshot to R2 (`pantheon-backups/diario/`, 30 days).

<!-- PANTHEON:INICIO -->
## Ficha de despliegue (Pantheon)

Este proyecto está registrado en Pantheon. Su ficha vive en `~/code/app-pantheon/fichas/<slug>.md`
(no en este repo): créala o actualízala con la skill `pantheon-app-sheet`. Si en una sesión cambia el
stack, los servicios externos, las variables de entorno o el método de despliegue, actualízala antes de terminar.
<!-- PANTHEON:FIN -->
