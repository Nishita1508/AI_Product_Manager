import { useState, useEffect, useRef } from 'react';
import { PRIORITIES, STATUSES, updateTask, deleteTask } from '../api';

function initials(owner) {
  const o = (owner || '').trim();
  if (!o) return '–';
  return o[0].toUpperCase();
}

function priorityClass(p) {
  p = (p || '').toLowerCase();
  if (p === 'high') return 'high';
  if (p === 'low') return 'low';
  return 'medium';
}

function statusClass(s) {
  if (s === 'Done') return 'done';
  if (s === 'In Progress') return 'progress';
  return 'todo';
}

export default function TaskItem({ task, onUpdated, onDeleted, isJustAdded }) {
  const [description, setDescription] = useState(task.description || '');
  const [owner, setOwner] = useState(task.owner || '');
  const [dueDate, setDueDate] = useState(task.dueDate || '');
  const [priority, setPriority] = useState(task.priority || 'Medium');
  const [status, setStatus] = useState(task.status || 'To Do');

  const descRef = useRef(null);

  useEffect(() => {
    setDescription(task.description || '');
    setOwner(task.owner || '');
    setDueDate(task.dueDate || '');
    setPriority(task.priority || 'Medium');
    setStatus(task.status || 'To Do');
  }, [task]);

  useEffect(() => {
    const el = descRef.current;
    if (el) {
      el.style.height = 'auto';
      el.style.height = `${el.scrollHeight}px`;
    }
  }, [description]);

  const saveField = async (field, val) => {
    try {
      const updated = await updateTask(task.id, { [field]: val });
      onUpdated(updated);
    } catch (err) {
      console.error(`Failed to save task ${field}:`, err);
    }
  };

  const handleDescBlur = () => {
    if (description.trim() !== (task.description || '')) {
      saveField('description', description.trim());
    }
  };

  const handleOwnerBlur = () => {
    if (owner.trim() !== (task.owner || '')) {
      saveField('owner', owner.trim());
    }
  };

  const handleDueDateChange = (e) => {
    const val = e.target.value;
    setDueDate(val);
    saveField('dueDate', val);
  };

  const handlePriorityChange = (e) => {
    const val = e.target.value;
    setPriority(val);
    saveField('priority', val);
  };

  const handleStatusChange = (e) => {
    const val = e.target.value;
    setStatus(val);
    saveField('status', val);
  };

  const handleDelete = async () => {
    try {
      await deleteTask(task.id);
      onDeleted(task.id);
    } catch (err) {
      console.error('Failed to delete task:', err);
    }
  };

  const stampClass = isJustAdded ? 'stamp' : '';

  return (
    <div className="apm-card">
      <div className="apm-card-top">
        <div className={`apm-monogram ${stampClass}`}>{initials(owner)}</div>
        <div className="apm-card-desc-wrap">
          <textarea
            ref={descRef}
            className="apm-card-desc"
            rows={1}
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            onBlur={handleDescBlur}
          />
        </div>
        <div className={`apm-seal ${priorityClass(priority)}`} title={`${priority} priority`} />
      </div>

      <div className="apm-card-bottom">
        <div className="apm-field">
          <span>owner</span>
          <input
            type="text"
            className="owner-input"
            value={owner}
            onChange={(e) => setOwner(e.target.value)}
            onBlur={handleOwnerBlur}
            placeholder="unassigned"
          />
        </div>

        <div className="apm-field">
          <span>due</span>
          <input
            type="date"
            value={dueDate}
            onChange={handleDueDateChange}
          />
        </div>

        <div className="apm-field">
          <span>priority</span>
          <select
            className="priority-select"
            value={priority}
            onChange={handlePriorityChange}
          >
            {PRIORITIES.map((p) => (
              <option key={p} value={p}>
                {p}
              </option>
            ))}
          </select>
        </div>

        <select
          className={`apm-status-select ${statusClass(status)}`}
          value={status}
          onChange={handleStatusChange}
        >
          {STATUSES.map((s) => (
            <option key={s} value={s}>
              {s}
            </option>
          ))}
        </select>

        <button className="apm-del" onClick={handleDelete} title="Delete task">
          ✕
        </button>
      </div>
    </div>
  );
}
