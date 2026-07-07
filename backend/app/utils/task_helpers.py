from typing import Any, Optional


VALID_PRIORITIES = {"High", "Medium", "Low"}
VALID_STATUSES = {"To Do", "In Progress", "Done"}


class ValidationError(Exception):
    pass


def row_to_api(row) -> dict:
    data = dict(row)
    return {
        "id": str(data["id"]),
        "description": data["description"],
        "owner": data["owner"] or "",
        "dueDate": data.get("due_date") or "",
        "priority": data["priority"],
        "status": data["status"],
        "sourceText": data.get("source_text"),
        "createdAt": data["created_at"],
        "updatedAt": data["updated_at"],
    }


def build_filter_clause(
    owner: Optional[str], status: Optional[str], priority: Optional[str]
) -> tuple[str, list[Any]]:
    conditions: list[str] = []
    params: list[Any] = []

    if owner:
        conditions.append("owner = ?")
        params.append(owner)
    if status:
        conditions.append("status = ?")
        params.append(status)
    if priority:
        conditions.append("priority = ?")
        params.append(priority)

    where = f"WHERE {' AND '.join(conditions)}" if conditions else ""
    return where, params


def parse_patch_body(body: dict) -> dict[str, Any]:
    field_map = {
        "description": "description",
        "owner": "owner",
        "dueDate": "due_date",
        "priority": "priority",
        "status": "status",
    }
    data: dict[str, Any] = {}

    for api_key, db_key in field_map.items():
        if api_key not in body:
            continue
        value = body[api_key]

        if api_key == "description":
            if not isinstance(value, str) or not value.strip():
                raise ValidationError("description must be a non-empty string.")
            data[db_key] = value.strip()
        elif api_key == "owner":
            if value is None or (isinstance(value, str) and not value.strip()):
                data[db_key] = None
            elif isinstance(value, str):
                data[db_key] = value.strip()
            else:
                raise ValidationError("owner must be a string or null.")
        elif api_key == "dueDate":
            if value is None or value == "":
                data[db_key] = None
            elif isinstance(value, str):
                from datetime import date

                try:
                    date.fromisoformat(value)
                except ValueError as exc:
                    raise ValidationError("dueDate must be YYYY-MM-DD.") from exc
                data[db_key] = value
            else:
                raise ValidationError("dueDate must be a date string or null.")
        elif api_key == "priority":
            if value not in VALID_PRIORITIES:
                raise ValidationError(
                    f"Invalid priority: {value}"
                )
            data[db_key] = value
        elif api_key == "status":
            if value not in VALID_STATUSES:
                raise ValidationError(
                    f"Invalid status: {value}"
                )
            data[db_key] = value

    return data


def build_update_sql(data: dict[str, Any]) -> tuple[str, list[Any]]:
    set_parts = [f"{col} = ?" for col in data]
    params = list(data.values())
    return ", ".join(set_parts), params
