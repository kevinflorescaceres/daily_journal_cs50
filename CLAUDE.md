# CLAUDE.md

## Project

Minimal Flask CRUD journal (CS50x final project). Plain `sqlite3` with no ORM, Jinja templates styled with Bootstrap 5.3 loaded from the jsDelivr CDN. The old PythonAnywhere deploy is down; it is moving to the Pantheon VPS (`diario.florescaceres.cl`), see the Pantheon ficha.

## Commands

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
flask init-db      # runs schema.sql, which DROPs and recreates `entries`: wipes all data
flask run          # http://127.0.0.1:5000 (Flask auto-discovers app.py); or `python app.py` for debug mode
```

There are no tests, no linter config and no build step.

## Architecture

- `app.py` builds a module-level `app` (no app factory). Config is hardcoded: `SECRET_KEY='dev'` and `DATABASE=instance/journal.db` (under `app.instance_path`, which is gitignored). `/` redirects to `entries.home`.
- `db.py` follows the Flask tutorial pattern: `get_db()` caches one connection per request on `g` (`sqlite3.Row` rows, `PARSE_DECLTYPES`), `close_db` runs on app-context teardown, and `init_app()` registers the `init-db` CLI command. A custom converter turns `timestamp` columns into `datetime`, so `created_at` arrives in templates as a `datetime`.
- `entries.py` holds the `entries` blueprint (`url_prefix='/entries'`) with every CRUD route: `/`, `/add`, `/edit/<id>`, `/delete/<id>`. Each route handles GET (render form) and POST (write, then redirect to `entries.home`) in one function. Templates in `templates/` extend `base.html`.
- `schema.sql` is the only schema definition: a single `entries` table. `tags` is a free-text column, not a separate table. There are no migrations, so a schema change means editing `schema.sql` and re-running `init-db` (destructive).

## Gotchas

- `delete()` calls `.close()` on the `g.db` connection by hand, unlike the other routes. Any `get_db()` call later in that request would use a closed connection.
- The README mentions a `wsgi.py` for PythonAnywhere, but it isn't in the repo: it lives only on the server.
- There's no CSRF protection, no auth and no form validation: missing form fields raise `KeyError` (400).
- Before deploying to the VPS: `SECRET_KEY='dev'` is hardcoded and must come from an env var, and the SQLite file lives in
  `instance/`, so the container needs a persistent volume there or every deploy wipes the journal.

<!-- PANTHEON:INICIO -->
## Ficha de despliegue (Pantheon)

Este proyecto está registrado en Pantheon. Su ficha vive en `~/code/app-pantheon/fichas/<slug>.md`
(no en este repo): créala o actualízala con la skill `pantheon-app-sheet`. Si en una sesión cambia el
stack, los servicios externos, las variables de entorno o el método de despliegue, actualízala antes de terminar.
<!-- PANTHEON:FIN -->
