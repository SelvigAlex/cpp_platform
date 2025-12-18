Project: cpp_platform (Django)

Quick orientation
- This is a small Django site for learning C++: main apps are `core`, `users`, `theory`, and `tests`.
- Project settings: `cpp_platform/settings.py` — DB = SQLite (`db.sqlite3`), templates root = `templates/`, static = `static/`.
- Language is Russian (`LANGUAGE_CODE = 'ru-ru'`) and many UI strings/templates are in Russian.

Primary workflows (concrete commands, Windows PowerShell)
- Create/activate venv and install deps (repo has no pinned requirements):
  - `python -m venv .venv ; .\.venv\Scripts\Activate.ps1 ; pip install -r requirements.txt` (or `pip install django` if there is no requirements file)
- Run local server: `python manage.py migrate ; python manage.py runserver`
- Seed initial data (project includes a management command): `python manage.py seed_data`
- Create admin user: `python manage.py createsuperuser`
- Run tests: `python manage.py test` (or `python manage.py test tests` to limit to tests app)

Important structural notes for code edits
- Apps & URL wiring: top-level `cpp_platform/urls.py` routes to app views. Look at each app's `urls.py` for local routes.
- Templates: `templates/` is the project-wide templates dir; apps also have their own template subfolders (e.g., `tests/templates/tests/`). Use the same namespaced template paths.
- Static assets: CSS/JS under `static/` and referenced in `templates/base.html`. The project uses Prism for C++ syntax highlighting (`static/js/prism.js`, `prism-cpp.js`) and custom JS in `base.html` to convert triple-backtick snippets into highlighted code blocks.
- Models & seed: `theory.models` defines `Module` and `TheoryMaterial` (seed command uses these). When adding theory content prefer to use the same `order_number` pattern for sorting.

Conventions & patterns discovered (follow these)
- Content with code blocks: raw content sometimes stores Markdown-like blocks (```cpp ... ```). `templates/base.html` contains JS that transforms those blocks into Prism-highlighted code. When storing code in DB fields, keep C++ snippets inside triple backticks for the front-end to pick them up.
- Authorization routes: `LOGIN_URL = 'login'`, `LOGIN_REDIRECT_URL = 'home'`. Templates use `{% url 'profile' %}`, `{% url 'logout' %}`, etc. Use these named URLs rather than hardcoding paths.
- Templatetags: `theory/templatetags/` includes helpers (e.g., `code_tags.py`, `theory_tags.py`) — prefer using templatetags for presentation logic instead of putting HTML processing in views.

Testing & DB notes
- DB is SQLite at repo root (`db.sqlite3`). Tests will create their own test DB by default.
- If a change touches models, add/inspect migrations: `python manage.py makemigrations ; python manage.py migrate`.

Integration points / gotchas
- No pinned dependency file found in repo snapshot. Expect to add `requirements.txt` for reproducible environments if you plan to run CI or share exact versions.
- `settings.py` currently has DEBUG = True and an embedded SECRET_KEY — treat this as unsafe for production. For agent tasks, don't change DEBUG without coordinating.
- The site relies on local static files; the dev server serves them automatically but CI or production must run `collectstatic` (`python manage.py collectstatic`) and configure `STATIC_ROOT` properly.

Where to look for examples
- `templates/base.html` — layout, Prism integration, JS used to render code blocks, header/sidebar UI.
- `theory/management/commands/seed_data.py` — canonical example of how app data is seeded and how `Module` / `TheoryMaterial` are created.
- `cpp_platform/settings.py` — DB, templates, static, installed apps, and auth redirects (use these values when adding features).
- `tests/` app — examples of test templates and how tests are organized.

Behavioral rules for AI edits
- Prefer minimal, backward-compatible changes. If you change templates, preserve Russian text unless asked to internationalize.
- When adding code examples to DB fixtures or seeders, keep the triple-backtick `cpp` fenced format — front-end JS expects that.
- Avoid changing global settings like `DEBUG` or `SECRET_KEY` without a human reviewer.

If anything above is unclear or you'd like the instructions expanded to include CI commands, a pinned `requirements.txt`, or example unit tests to add, tell me which section to expand.
