import uuid

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.database import get_db
from app.services.llm import LLMError, extract_tasks_from_notes
from app.utils.task_helpers import row_to_api

router = APIRouter(prefix="/api/extract", tags=["extract"])


class ExtractRequest(BaseModel):
    notes: str


@router.post("", status_code=201)
def extract_tasks(body: ExtractRequest):
    notes = body.notes
    if not notes or not notes.strip():
        raise HTTPException(status_code=400, detail={"error": "Notes cannot be empty."})

    notes = notes.strip()

    try:
        extracted = extract_tasks_from_notes(notes)
    except LLMError as exc:
        raise HTTPException(status_code=exc.status_code, detail={"error": str(exc)})

    created = []
    with get_db() as conn:
        for task in extracted:
            task_id = str(uuid.uuid4())
            conn.execute(
                """
                INSERT INTO tasks (id, description, owner, due_date, priority, source_text)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    task_id,
                    task["description"],
                    task["owner"],
                    task["dueDate"],
                    task["priority"],
                    notes,
                ),
            )
            row = conn.execute(
                """
                SELECT id, description, owner, due_date, priority, status,
                       source_text, created_at, updated_at
                FROM tasks WHERE id = ?
                """,
                (task_id,),
            ).fetchone()
            created.append(row_to_api(row))

    return created
