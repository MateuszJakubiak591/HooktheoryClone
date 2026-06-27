# ChordLab

ChordLab is a Hooktheory-inspired music theory workspace built with Django, React, and SQLite. It is not affiliated with Hooktheory and does not copy its branding, datasets, or proprietary content.

## What is included

- Django backend with a SQLite database.
- JSON API for creating, reading, updating, and deleting chord progressions.
- React frontend with a progression editor, roman-numeral analysis, key/mode controls, and Web Audio playback.
- Seed data command for a few public demo progressions.

## Project layout

```text
hooktheory_clone/
  backend/
    manage.py
    config/
    progressions/
  frontend/
    package.json
    src/
```

## Backend setup

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_progressions
python manage.py runserver 8000
```

If the environment already has the local `.venv` prepared, you can also run:

```powershell
.\start-backend.ps1
```

## Frontend setup

```powershell
cd frontend
npm install
npm run dev
```

In this Codex workspace, where Node is provided by the bundled runtime, use:

```powershell
.\start-frontend.ps1
```

The frontend dev server proxies `/api/*` to `http://127.0.0.1:8000`.

## Useful endpoints

- `GET /api/health/`
- `GET /api/progressions/`
- `POST /api/progressions/`
- `GET /api/progressions/<id>/`
- `PATCH /api/progressions/<id>/`
- `DELETE /api/progressions/<id>/`
- `GET /api/theory/suggestions/?key=C&mode=major`
