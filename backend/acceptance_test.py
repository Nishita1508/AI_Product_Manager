import csv
import io
import json
import os
import sqlite3
import sys
import uuid
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE = os.environ.get("TEST_API_BASE", "http://localhost:8000/api")
HAS_LLM_KEY = bool(os.environ.get("GEMINI_API_KEY", "").strip())
DB_PATH = Path(os.environ.get("DATABASE_URL", "./data/tasks.db"))

SAMPLE_NOTE = """Product sync — July 7, 2026

Marcus: We need the auth flow fixed ASAP — it's blocking QA. Target Friday.
Sarah volunteered to update the onboarding copy. No rush on that, whenever works.
Priya will prepare the investor deck before end of month.
We should also review the API rate limits — medium priority, due next Tuesday.
Nobody assigned yet: migrate staging DB to the new cluster."""


def request(method, path, body=None, params=None):
    url = f"{BASE}{path}"
    if params:
        url += "?" + urllib.parse.urlencode(params)
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={"Content-Type": "application/json"} if data else {},
    )
    try:
        with urllib.request.urlopen(req) as resp:
            raw = resp.read()
            if resp.status == 204:
                return resp.status, None
            return resp.status, json.loads(raw) if raw else None
    except urllib.error.HTTPError as exc:
        raw = exc.read()
        try:
            payload = json.loads(raw)
        except json.JSONDecodeError:
            payload = {"error": raw.decode()}
        return exc.code, payload


def export_csv(params=None):
    query = urllib.parse.urlencode(params or {})
    url = f"{BASE}/tasks/export"
    if query:
        url += f"?{query}"
    with urllib.request.urlopen(url) as resp:
        return resp.read().decode()


def assert_ok(cond, msg):
    if not cond:
        print(f"FAIL: {msg}")
        sys.exit(1)
    print(f"PASS: {msg}")


def seed_tasks():
    seeds = [
        {"description": "Fix auth flow", "owner": "Marcus", "dueDate": "2026-07-10", "priority": "High", "status": "To Do"},
        {"description": "Update onboarding copy", "owner": "Sarah", "dueDate": None, "priority": "Low", "status": "To Do"},
        {"description": "Prepare investor deck", "owner": "Priya", "dueDate": "2026-07-31", "priority": "Medium", "status": "In Progress"},
    ]
    conn = sqlite3.connect(DB_PATH)
    created_ids = []
    try:
        for seed in seeds:
            task_id = str(uuid.uuid4())
            conn.execute(
                """
                INSERT INTO tasks (id, description, owner, due_date, priority, status, source_text)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    task_id,
                    seed["description"],
                    seed["owner"],
                    seed["dueDate"],
                    seed["priority"],
                    seed["status"],
                    SAMPLE_NOTE,
                ),
            )
            created_ids.append(task_id)
        conn.commit()
    finally:
        conn.close()
    return created_ids


def main():
    print("=== AI Project Manager acceptance tests ===\n")

    # 7. Empty note
    status, body = request("POST", "/extract", {"notes": "   "})
    assert_ok(status == 400, "Empty note returns 400")

    created_ids = []

    if HAS_LLM_KEY and os.environ.get("GEMINI_API_KEY") != "your_gemini_api_key_here":
        # 1. Extract tasks
        status, tasks = request("POST", "/extract", {"notes": SAMPLE_NOTE})
        assert_ok(status == 201, f"Extract returns 201 (got {status})")
        assert_ok(isinstance(tasks, list) and len(tasks) >= 3, f"Extracted >= 3 tasks (got {len(tasks)})")

        priorities = {t["priority"] for t in tasks}
        assert_ok("High" in priorities, "At least one High priority inferred")
        assert_ok(any(t.get("owner") for t in tasks), "At least one owner inferred")
        assert_ok(any(t.get("dueDate") for t in tasks), "At least one due date inferred")

        created_ids = [t["id"] for t in tasks]
    else:
        print("SKIP: GEMINI_API_KEY not set — seeding tasks manually for CRUD/filter tests")
        created_ids = seed_tasks()
        assert_ok(len(created_ids) >= 3, "Seeded >= 3 tasks")

    # 3. Edit and persist
    task_id = created_ids[0]
    status, updated = request("PATCH", f"/tasks/{task_id}", {
        "description": "Fix auth flow ASAP",
        "owner": "Marcus Updated",
        "dueDate": "2026-07-11",
        "priority": "Medium",
        "status": "In Progress",
    })
    assert_ok(status == 200, "PATCH returns 200")
    assert_ok(updated["description"] == "Fix auth flow ASAP", "Description persisted")
    assert_ok(updated["owner"] == "Marcus Updated", "Owner persisted")
    assert_ok(updated["dueDate"] == "2026-07-11", "Due date persisted")
    assert_ok(updated["status"] == "In Progress", "Status persisted")

    status, all_tasks = request("GET", "/tasks")
    refreshed = next(t for t in all_tasks if t["id"] == task_id)
    assert_ok(refreshed["owner"] == "Marcus Updated", "Edit survives refetch")

    # 4. Filters
    status, filtered = request("GET", "/tasks", params={"owner": "Marcus Updated"})
    assert_ok(all(t["owner"] == "Marcus Updated" for t in filtered), "Owner filter works")

    status, filtered = request("GET", "/tasks", params={"status": "In Progress"})
    assert_ok(all(t["status"] == "In Progress" for t in filtered), "Status filter works")

    status, filtered = request("GET", "/tasks", params={"priority": "Low"})
    assert_ok(all(t["priority"] == "Low" for t in filtered), "Priority filter works")

    status, filtered = request("GET", "/tasks", params={"owner": "Sarah", "priority": "Low"})
    assert_ok(
        all(t["owner"] == "Sarah" and t["priority"] == "Low" for t in filtered),
        "Combined filters work",
    )

    status, filtered = request("GET", "/tasks", params={"owner": "Nonexistent Person"})
    assert_ok(len(filtered) == 0, "No results for impossible filter")

    # 5. Export CSV
    csv_text = export_csv({"owner": "Sarah"})
    reader = csv.DictReader(io.StringIO(csv_text))
    rows = list(reader)
    assert_ok(len(rows) >= 1, "CSV export returns filtered rows")
    assert_ok(
        set(reader.fieldnames) == {"Description", "Owner", "Due Date", "Priority", "Status"},
        "CSV columns correct",
    )
    assert_ok(all(r["Owner"] == "Sarah" for r in rows), "CSV respects owner filter")

    # 6. Delete
    delete_id = created_ids[-1]
    status, _ = request("DELETE", f"/tasks/{delete_id}")
    assert_ok(status == 204, "DELETE returns 204")

    status, remaining = request("GET", "/tasks")
    assert_ok(all(t["id"] != delete_id for t in remaining), "Deleted task gone after refetch")

    # Invalid enum
    status, body = request("PATCH", f"/tasks/{task_id}", {"priority": "Urgent"})
    assert_ok(status == 400, "Invalid priority returns 400")

    print("\n=== All acceptance tests passed ===")


if __name__ == "__main__":
    main()
