import csv
import io
from typing import Iterable


def tasks_to_csv(tasks: Iterable[dict]) -> str:
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Description", "Owner", "Due Date", "Priority", "Status"])
    for task in tasks:
        writer.writerow([
            task.get("description", ""),
            task.get("owner") or "",
            task.get("dueDate") or "",
            task.get("priority", ""),
            task.get("status", ""),
        ])
    return output.getvalue()
