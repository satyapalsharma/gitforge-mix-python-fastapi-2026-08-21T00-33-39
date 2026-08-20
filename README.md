# Team Task & Sprint Management API

A REST API for small agile teams to manage task boards, track 2-week sprints, and generate progress reports. Built with FastAPI and SQLite for zero-config deployment, with JWT auth and role-based access control for team security.

---

## Features

- **User Authentication & Authorization**
  - JWT-based login and signup
  - Role-based access control: `member`, `admin`, `super_admin`
  - Password hashing with bcrypt

- **Team Management**
  - Create, update, and delete teams
  - List all teams the current user belongs to
  - View team member list with roles

- **Sprint Management**
  - Create, update, and delete sprints scoped to a team
  - Sprint status tracking (`planned`, `active`, `completed`)
  - Sprint summary endpoint with completion metrics

- **Task Management**
  - Create, update, and delete tasks within a team
  - Assign tasks to sprints
  - Task status tracking (`todo`, `in_progress`, `done`)
  - Priority levels and story points
  - Assignee management (restricted to team admins)

- **Progress Reporting**
  - Sprint summary with total tasks, completed count, in-progress count, and completion percentage

- **Developer Experience**
  - Auto-generated OpenAPI docs at `/docs`
  - Async SQLAlchemy with SQLite for zero-config setup
  - Global exception handling with structured logging
  - Health check endpoint at `/`

---

## Project Structure

```
.
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app, lifespan, exception handlers
│   ├── config.py               # Pydantic Settings (env vars)
│   ├── dependencies.py         # Reusable dependency functions (role checks, admin checks)
│   ├── core/
│   │   ├── deps.py             # Auth dependencies (get_current_user, check_team_membership)
│   │   ├── errors.py           # Custom exception classes
│   │   ├── logger.py           # Structured logging utility
│   │   └── security.py         # Password hashing, JWT encode/decode
│   ├── db/
│   │   ├── session.py          # Async SQLAlchemy engine & session factory
│   │   └── base.py             # DeclarativeBase subclass
│   ├── models/
│   │   ├── user.py             # User model + Role enum
│   │   ├── team.py             # Team model
│   │   ├── team_membership.py  # TeamMembership join table
│   │   ├── sprint.py           # Sprint model
│   │   ├── task.py             # Task model + TaskStatus enum
│   │   └── sprint_task.py      # SprintTask association model
│   ├── schemas/
│   │   ├── user.py             # UserCreate, UserRead, UserRoleUpdate, Token
│   │   ├── team.py             # TeamCreate, TeamRead, MemberResponse, etc.
│   │   ├── sprint.py           # SprintCreate, SprintRead, SprintSummary
│   │   ├── task.py             # TaskCreate, TaskRead, TaskUpdate, AssigneeUpdate
│   │   └── common.py           # PaginationParams, PaginatedResponse
│   ├── services/
│   │   ├── auth.py             # AuthService (register, authenticate)
│   │   ├── team.py             # TeamService (CRUD)
│   │   ├── sprint.py           # SprintService (CRUD)
│   │   └── task.py             # TaskService (CRUD, assignee updates)
│   └── routers/
│       ├── auth.py             # /auth/signup, /auth/login
│       ├── teams.py            # /teams/*
│       ├── sprints.py          # /sprints/*
│       ├── tasks.py            # /tasks/*
│       └── users.py            # /me, /{user_id}/role
├── tests/
│   ├── conftest.py             # Pytest fixtures, async event loop
│   └── test_health.py          # Health check test
├── requirements.txt
├── .env.example
└── README.md
```

---

## Tech Stack

| Component       | Technology                          |
|-----------------|-------------------------------------|
| Framework       | FastAPI                             |
| Database        | SQLite (via SQLAlchemy async)       |
| ORM             | SQLAlchemy 2.0                      |
| Auth            | JWT (python-jose) + bcrypt (passlib) |
| Validation      | Pydantic v2                         |
| Config          | pydantic-settings                   |
| Testing         | pytest + httpx                      |
| Migrations      | Alembic                             |

---

## Prerequisites

- **Python 3.10+** — required for `async`/`await` syntax and `|` union types
- **Email/SMS Service** (email): Sign up for the service and set the API key in `.env`
  - Development alternative: Console.log / file-based email stub for development

---

## Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/your-org/team-task-sprint-api.git
cd team-task-sprint-api
```

### 2. Create a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate   # Linux / macOS
.venv\\Scripts\\activate    # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy `.env.example` to `.env` and fill in the values:

```bash
cp .env.example .env
```

At minimum, set a strong `SECRET_KEY` for JWT signing in production.

### 5. Run the application

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`.

---

## API Documentation

Once the server is running, interactive API docs are available at:

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

All endpoints are prefixed with `/api/v1`.

---

## Usage Examples

### Sign Up

```bash
curl -X POST "http://localhost:8000/api/v1/auth/signup" \
  -H "Content-Type: application/json" \
  -d '{"email": "alice@example.com", "full_name": "Alice", "password": "securepass123"}'
```

### Log In

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=alice@example.com&password=securepass123"
```

Response:

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### Create a Team

```bash
curl -X POST "http://localhost:8000/api/v1/teams/" \
  -H "Authorization: Bearer <ACCESS_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"name": "Engineering", "description": "Core engineering team"}'
```

### List Teams

```bash
curl -X GET "http://localhost:8000/api/v1/teams/" \
  -H "Authorization: Bearer <ACCESS_TOKEN>"
```

### Create a Sprint

```bash
curl -X POST "http://localhost:8000/api/v1/sprints/" \
  -H "Authorization: Bearer <ACCESS_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"team_id": 1, "name": "Sprint 1", "start_date": "2024-06-01", "end_date": "2024-06-14"}'
```

### Get Sprint Summary

```bash
curl -X GET "http://localhost:8000/api/v1/sprints/1/summary" \
  -H "Authorization: Bearer <ACCESS_TOKEN>"
```

Response:

```json
{
  "sprint_id": 1,
  "total_tasks": 8,
  "completed_count": 3,
  "in_progress_count": 2,
  "completion_percentage": 37.5
}
```

### Create a Task

```bash
curl -X POST "http://localhost:8000/api/v1/tasks/" \
  -H "Authorization: Bearer <ACCESS_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"team_id": 1, "title": "Implement login", "priority": "high", "story_points": 5}'
```

### Update Task Status

```bash
curl -X PATCH "http://localhost:8000/api/v1/tasks/1" \
  -H "Authorization: Bearer <ACCESS_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"status": "in_progress"}'
```

### Assign a Task (Team Admin Only)

```bash
curl -X PATCH "http://localhost:8000/api/v1/tasks/1/assignee" \
  -H "Authorization: Bearer <ACCESS_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"assignee_id": 2}'
```

### Get Current User Profile

```bash
curl -X GET "http://localhost:8000/api/v1/me" \
  -H "Authorization: Bearer <ACCESS_TOKEN>"
```

---

## Running Tests

```bash
pytest
```

---

## License

MIT — see [LICENSE](LICENSE) for details.
