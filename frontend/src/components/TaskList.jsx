import TaskItem from './TaskItem';
import { PRIORITIES, STATUSES, getExportUrl } from '../api';

export default function TaskList({
  tasks,
  allTasks,
  filters,
  onFilterChange,
  onTaskUpdated,
  onTaskDeleted,
  loading,
  justAddedIds,
  triggerToast,
}) {
  const owners = [
    ...new Set(
      allTasks
        .map((t) => t.owner)
        .filter((o) => o && o.trim())
    ),
  ].sort();

  const handleExport = () => {
    if (tasks.length === 0) {
      triggerToast('No tasks to export yet');
      return;
    }
    window.location.href = getExportUrl(filters);
    triggerToast('Exported tasks.csv');
  };

  const isEmpty = allTasks.length === 0;
  const noResults = !isEmpty && tasks.length === 0;

  return (
    <div className="apm-chart">
      <div className="apm-toolbar">
        <div className="apm-filters">
          <select
            className="apm-filter"
            id="filter-owner"
            value={filters.owner}
            onChange={(e) => onFilterChange({ ...filters, owner: e.target.value })}
          >
            <option value="">All owners</option>
            {owners.map((o) => (
              <option key={o} value={o}>
                {o}
              </option>
            ))}
          </select>

          <select
            className="apm-filter"
            id="filter-status"
            value={filters.status}
            onChange={(e) => onFilterChange({ ...filters, status: e.target.value })}
          >
            <option value="">All statuses</option>
            {STATUSES.map((s) => (
              <option key={s} value={s}>
                {s}
              </option>
            ))}
          </select>

          <select
            className="apm-filter"
            id="filter-priority"
            value={filters.priority}
            onChange={(e) => onFilterChange({ ...filters, priority: e.target.value })}
          >
            <option value="">All priorities</option>
            {PRIORITIES.map((p) => (
              <option key={p} value={p}>
                {p}
              </option>
            ))}
          </select>

          <button
            className="apm-btn apm-btn-ghost"
            id="apm-export"
            onClick={handleExport}
          >
            Export CSV
          </button>
        </div>
        <div className="apm-count" id="apm-count">
          {tasks.length} assigned
        </div>
      </div>

      <div className="apm-cards" id="apm-cards">
        {isEmpty ? (
          <div className="apm-empty">
            <b>No one's been assigned yet.</b>
            <br />
            Paste notes on the left and click Assign tasks.
          </div>
        ) : noResults ? (
          <div className="apm-empty">No one matches these filters.</div>
        ) : (
          tasks.map((task) => (
            <TaskItem
              key={task.id}
              task={task}
              onUpdated={onTaskUpdated}
              onDeleted={onTaskDeleted}
              isJustAdded={justAddedIds.has(task.id)}
            />
          ))
        )}
      </div>
    </div>
  );
}
