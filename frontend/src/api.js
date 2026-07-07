const API_BASE = '/api';

async function handleResponse(res) {
  if (res.status === 204) return null;

  const data = await res.json().catch(() => ({}));

  if (!res.ok) {
    let message =
      data.error ||
      (typeof data.detail === 'object' && !Array.isArray(data.detail) && data.detail?.error) ||
      (typeof data.detail === 'string' && data.detail);

    if (!message && Array.isArray(data.detail)) {
      message = data.detail.map((item) => item.msg).join(', ');
    }

    throw new Error(message || `Request failed with status ${res.status}`);
  }

  return data;
}

export async function extractTasks(notes) {
  const res = await fetch(`${API_BASE}/extract`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ notes }),
  });
  return handleResponse(res);
}

export async function fetchTasks(filters = {}) {
  const params = new URLSearchParams();
  if (filters.owner) params.set('owner', filters.owner);
  if (filters.status) params.set('status', filters.status);
  if (filters.priority) params.set('priority', filters.priority);

  const query = params.toString();
  const url = query ? `${API_BASE}/tasks?${query}` : `${API_BASE}/tasks`;
  const res = await fetch(url);
  return handleResponse(res);
}

export async function updateTask(id, updates) {
  const res = await fetch(`${API_BASE}/tasks/${id}`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(updates),
  });
  return handleResponse(res);
}

export async function deleteTask(id) {
  const res = await fetch(`${API_BASE}/tasks/${id}`, { method: 'DELETE' });
  return handleResponse(res);
}

export function getExportUrl(filters = {}) {
  const params = new URLSearchParams();
  if (filters.owner) params.set('owner', filters.owner);
  if (filters.status) params.set('status', filters.status);
  if (filters.priority) params.set('priority', filters.priority);

  const query = params.toString();
  return query ? `${API_BASE}/tasks/export?${query}` : `${API_BASE}/tasks/export`;
}

export const SAMPLE_NOTE = `Product sync — July 7, 2026

Marcus: We need the auth flow fixed ASAP — it's blocking QA. Target Friday.
Sarah volunteered to update the onboarding copy. No rush on that, whenever works.
Priya will prepare the investor deck before end of month.
We should also review the API rate limits — medium priority, due next Tuesday.
Nobody assigned yet: migrate staging DB to the new cluster.`;

export const PRIORITIES = ['High', 'Medium', 'Low'];
export const STATUSES = ['To Do', 'In Progress', 'Done'];
