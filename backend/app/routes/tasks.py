import uuid

from fastapi import APIRouter, Body, HTTPException, Query, Response

from app.database import fetch_all, fetch_one, get_db
from app.utils.csv_export import tasks_to_csv
from app.utils.task_helpers import (
    ValidationError,
    build_filter_clause,
    build_update_sql,
    parse_patch_body,
    row_to_api,
)
from fastapi.responses import StreamingResponse
from typing import Optional

router = APIRouter(prefix="/api/tasks", tags=["tasks"])


def _get_filtered_tasks(conn, owner: Optional[str], status: Optional[str], priority: Optional[str]):
    where, params = build_filter_clause(owner, status, priority)
    query = f"""
        SELECT id, description, owner, due_date, priority, status,
               source_text, created_at, updated_at
        FROM tasks
        {where}
        ORDER BY created_at DESC
    """
    return fetch_all(conn, query, params)


@router.get("/export")
def export_tasks(
    owner: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    priority: Optional[str] = Query(None),
):
    with get_db() as conn:
        rows = _get_filtered_tasks(conn, owner, status, priority)
    tasks = [row_to_api(row) for row in rows]
    csv_content = tasks_to_csv(tasks)

    return StreamingResponse(
        iter([csv_content]),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="tasks.csv"'},
    )


@router.get("")
def list_tasks(
    owner: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    priority: Optional[str] = Query(None),
):
    with get_db() as conn:
        rows = _get_filtered_tasks(conn, owner, status, priority)
    return [row_to_api(row) for row in rows]


@router.patch("/{task_id}")
def update_task(task_id: str, body: dict = Body(...)):
    try:
        data = parse_patch_body(body)
    except ValidationError as exc:
        raise HTTPException(status_code=400, detail={"error": str(exc)})

    if not data:
        raise HTTPException(status_code=400, detail={"error": "No valid fields to update."})

    set_clause, params = build_update_sql(data)
    params.append(task_id)

    with get_db() as conn:
        existing = fetch_one(conn, "SELECT id FROM tasks WHERE id = ?", (task_id,))
        if not existing:
            raise HTTPException(status_code=404, detail={"error": "Task not found."})

        conn.execute(
            f"""
            UPDATE tasks SET {set_clause}
            WHERE id = ?
            """,
            params,
        )
        row = fetch_one(
            conn,
            """
            SELECT id, description, owner, due_date, priority, status,
                   source_text, created_at, updated_at
            FROM tasks WHERE id = ?
            """,
            (task_id,),
        )
        return row_to_api(row)


@router.delete("/{task_id}", status_code=204)
def delete_task(task_id: str):
    with get_db() as conn:
        existing = fetch_one(conn, "SELECT id FROM tasks WHERE id = ?", (task_id,))
        if not existing:
            raise HTTPException(status_code=404, detail={"error": "Task not found."})

        conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))

    return Response(status_code=204)
