# Task Manager API

A simple backend REST API built with **Flask** (Python) demonstrating core backend concepts: routing, GET/POST endpoints, request handling, and data validation.

## Key Skills Demonstrated
- **Backend development**: Flask app structure, routing, JSON responses
- **Server-side logic**: in-memory data store, auto-incrementing IDs, filtering
- **API concepts**: REST conventions, HTTP methods & status codes, error handling
- **Data validation**: required fields, type checks, empty-string checks, clear error messages

## Setup

```bash
# 1. Create a virtual environment (optional but recommended)
python3 -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the server
python app.py
```

The API will start at `http://127.0.0.1:5000`.

## Endpoints

| Method | Endpoint          | Description                          |
|--------|-------------------|---------------------------------------|
| GET    | `/`                | Health check + endpoint list         |
| GET    | `/tasks`           | List all tasks (supports `?completed=true/false`) |
| GET    | `/tasks/<id>`      | Get a single task by ID              |
| POST   | `/tasks`           | Create a new task                    |
| PUT    | `/tasks/<id>`      | Update an existing task              |
| DELETE | `/tasks/<id>`      | Delete a task                        |

## Example Requests (curl)

**Create a task**
```bash
curl -X POST http://127.0.0.1:5000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Finish resume", "completed": false}'
```

**List all tasks**
```bash
curl http://127.0.0.1:5000/tasks
```

**Filter by completion status**
```bash
curl "http://127.0.0.1:5000/tasks?completed=true"
```

**Get one task**
```bash
curl http://127.0.0.1:5000/tasks/1
```

**Update a task**
```bash
curl -X PUT http://127.0.0.1:5000/tasks/1 \
  -H "Content-Type: application/json" \
  -d '{"completed": true}'
```

**Delete a task**
```bash
curl -X DELETE http://127.0.0.1:5000/tasks/1
```

## Validation Rules

| Field       | Rule                                                |
|-------------|------------------------------------------------------|
| `title`     | Required (on create), must be a non-empty string, max 200 chars |
| `completed` | Optional, must be `true` or `false` if provided     |

Invalid requests return `400 Bad Request` with a JSON `{"error": "..."}` message.
Missing resources return `404 Not Found`.

## Next Steps (if you want to extend this)
- Swap the in-memory list for a real database (SQLite via `sqlite3`, or an ORM like SQLAlchemy)
- Add user authentication (e.g., JWT tokens)
- Add pagination to `GET /tasks`
- Write automated tests with `pytest` + Flask's test client
- Deploy to a platform like Render, Railway, or PythonAnywhere
