import json
import re
from datetime import date
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

from app.config import GEMINI_API_KEY

MODEL = "gemini-2.5-flash"


class LLMError(Exception):
    def __init__(self, message: str, status_code: int = 502):
        super().__init__(message)
        self.status_code = status_code


# Pydantic models for structured schema
class TaskItem(BaseModel):
    description: str = Field(description="A clear, concise task description written as an action")
    owner: str = Field(description="The person's name if mentioned or clearly implied, otherwise empty string")
    dueDate: str = Field(description="Due date in YYYY-MM-DD format if a date or relative deadline is mentioned or inferable relative to today's date, otherwise empty string")
    priority: str = Field(description="One of 'High', 'Medium', 'Low' — infer from urgency language (default Medium)")


class ExtractionResult(BaseModel):
    tasks: list[TaskItem]


def build_system_prompt(today_iso: str) -> str:
    return f"""You are a project-management assistant. Extract discrete action items from meeting notes or task descriptions.
Today's date is {today_iso}.
Extract and return a list of tasks with exactly these details:
- "description": string, a clear, concise task description written as an action
- "owner": string, the person's name if mentioned or clearly implied, otherwise ""
- "dueDate": string in YYYY-MM-DD format if a date or relative deadline (e.g. "next Tuesday",
  "end of month", "Friday") is mentioned or inferable relative to today's date, otherwise ""
- "priority": one of "High", "Medium", "Low" — infer from urgency language (e.g. "blocking",
  "urgent", "ASAP" = High; "no rush", "whenever" = Low; default Medium if unclear)
If no clear tasks exist in the text, return an empty list of tasks."""


def validate_extracted_task(task: object) -> bool:
    if not isinstance(task, dict):
        return False
    if not isinstance(task.get("description"), str) or not task["description"].strip():
        return False
    if not isinstance(task.get("owner"), str):
        return False
    if not isinstance(task.get("dueDate"), str):
        return False
    if task.get("priority") not in ("High", "Medium", "Low"):
        return False
    return True


def extract_tasks_from_notes(notes: str) -> list[dict]:
    if not GEMINI_API_KEY:
        raise LLMError("GEMINI_API_KEY is not configured on the server.", 502)

    today_iso = date.today().isoformat()
    client = genai.Client(api_key=GEMINI_API_KEY)

    try:
        response = client.models.generate_content(
            model=MODEL,
            contents=notes,
            config=types.GenerateContentConfig(
                system_instruction=build_system_prompt(today_iso),
                response_mime_type="application/json",
                response_schema=ExtractionResult,
            ),
        )
    except Exception as exc:
        print(f"LLM API call failed: {exc}")
        raise LLMError(f"LLM extraction failed: {exc}", 502)

    if not response.text:
        raise LLMError("Extraction failed: empty response from LLM API.", 502)

    try:
        parsed = json.loads(response.text)
    except json.JSONDecodeError:
        print(f"Failed to parse LLM response. Raw response: {response.text}")
        raise LLMError(
            "Extraction failed: the AI returned a response that could not be parsed as JSON.",
            422,
        )

    tasks = parsed.get("tasks", [])

    return [
        {
            "description": task["description"].strip(),
            "owner": task["owner"].strip() or None,
            "dueDate": task["dueDate"].strip() or None,
            "priority": task["priority"],
        }
        for task in tasks
        if validate_extracted_task(task)
    ]
