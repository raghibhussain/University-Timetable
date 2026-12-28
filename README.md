# University-Timetable

Full-stack university timetable system.

- **Backend:** Python, FastAPI, SQLAlchemy, PostgreSQL (in `backend/`)
- **Frontend:** Next.js 15 (App Router, TypeScript) in `frontend/`
- **AI assistant:** Ollama (local model) for teacher class prep and student study plans
- **Security:** JWT Bearer token on every request + role-based access control (RBAC)

## Roles

| Role | Access |
| --- | --- |
| `Admin` | Full control of every resource: user accounts, teachers, students, courses, rooms, time slots, terms, timetables, sessions, teacher preferences |
| `Teacher` | Own published timetable, own courses, own preferences (create/edit), AI class-prep assistant |
| `Student` | Own published timetable, own enrolled courses, AI study / task planner |

## Backend setup

```bash
.venv/Scripts/python.exe -m pip install -r requirements.txt
```

Copy `.env.example` values into `.env` and set the database values. Optional values:

```env
JWT_SECRET_KEY=            # empty -> a random secret is stored once in .jwt_secret (gitignored)
ACCESS_TOKEN_EXPIRE_MINUTES=480
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1
```

Create the first Admin account:

```bash
.venv/Scripts/python.exe -m backend.app.scripts.seed_admin --email admin@university.edu --password "StrongPass123"
```

Run the API:

```bash
.venv/Scripts/python.exe -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

## Frontend setup

```bash
cd frontend
npm install
npm run dev
```

Open http://127.0.0.1:3000. The API URL is set in `frontend/.env.local` (`NEXT_PUBLIC_API_URL`).

## AI assistant (Ollama)

```bash
ollama pull llama3.1
ollama serve
```

The assistant reads the logged-in user's own courses, timetable and preferences as context.
If Ollama is not running, the backend returns a clear message and the dashboards still work.

## Auth and RBAC design

- `POST /api/v1/auth/login` returns a signed JWT (HS256) with `sub` = user account id and `exp`.
- `GET /api/v1/auth/me` returns the current account and linked teacher/student profile.
- `backend/app/api/deps.py` has `get_current_user` and `require_roles(...)`.
- `backend/app/api/v1/router.py` attaches role dependencies to every router:
  - all management routers -> Admin only
  - `teacher-preferences` -> Admin + Teacher, with ownership checks inside the router
  - `/me/*` and `/ai/*` -> any logged-in role, filtered to the caller's own data
- Passwords are hashed with Argon2 (`pwdlib`). Disabled accounts cannot log in and their tokens stop working.

## Key API endpoints

| Method | Path | Roles |
| --- | --- | --- |
| POST | `/api/v1/auth/login` | Public |
| GET | `/api/v1/auth/me` | Any |
| GET | `/api/v1/me/timetables`, `/me/timetable`, `/me/courses`, `/me/summary` | Any (own data only) |
| POST | `/api/v1/ai/chat`, GET `/api/v1/ai/health` | Any |
| GET/POST/PATCH/DELETE | `/api/v1/user-accounts`, `/teachers`, `/students`, `/courses`, `/rooms`, `/time-slots`, `/academic-terms`, `/timetables`, `/scheduled-sessions`, ... | Admin |
| GET/POST/PATCH | `/api/v1/teacher-preferences` | Admin (all), Teacher (own) |
| DELETE | `/api/v1/teacher-preferences/{id}` | Admin |
