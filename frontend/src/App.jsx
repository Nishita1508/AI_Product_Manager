import { useState, useEffect, useCallback } from 'react';
import InputPanel from './components/InputPanel';
import TaskList from './components/TaskList';
import { fetchTasks } from './api';

export default function App() {
  const [tasks, setTasks] = useState([]);
  const [allTasks, setAllTasks] = useState([]);
  const [filters, setFilters] = useState({ owner: '', status: '', priority: '' });
  const [loading, setLoading] = useState(true);
  const [justAddedIds, setJustAddedIds] = useState(new Set());
  const [toastMsg, setToastMsg] = useState('');
  const [showToast, setShowToast] = useState(false);

  const triggerToast = (msg) => {
    setToastMsg(msg);
    setShowToast(true);
  };

  useEffect(() => {
    if (showToast) {
      const timer = setTimeout(() => setShowToast(false), 2200);
      return () => clearTimeout(timer);
    }
  }, [showToast]);

  const loadTasks = useCallback(async (activeFilters = filters) => {
    setLoading(true);
    try {
      const [filtered, all] = await Promise.all([
        fetchTasks(activeFilters),
        fetchTasks({}),
      ]);
      setTasks(filtered);
      setAllTasks(all);
    } catch (err) {
      console.error('Failed to load tasks:', err);
    } finally {
      setLoading(false);
    }
  }, [filters]);

  useEffect(() => {
    loadTasks(filters);
  }, [filters, loadTasks]);

  const handleExtracted = (createdTasks) => {
    if (createdTasks && Array.isArray(createdTasks)) {
      const ids = new Set(createdTasks.map(t => t.id));
      setJustAddedIds(ids);
      triggerToast(`Assigned ${createdTasks.length} task${createdTasks.length === 1 ? '' : 's'}`);
    }
    loadTasks(filters);
  };

  const handleFilterChange = (newFilters) => {
    setFilters(newFilters);
  };

  const handleTaskUpdated = (updated) => {
    setTasks((prev) => prev.map((t) => (t.id === updated.id ? updated : t)));
    setAllTasks((prev) => prev.map((t) => (t.id === updated.id ? updated : t)));
    // Don't trigger loadTasks if we can just update local states.
    // However, filters might no longer match, so refetching helps maintain correct view:
    loadTasks(filters);
  };

  const handleTaskDeleted = (id) => {
    setTasks((prev) => prev.filter((t) => t.id !== id));
    setAllTasks((prev) => prev.filter((t) => t.id !== id));
    triggerToast('Task deleted');
  };

  return (
    <div className="apm-root">
      <div className="apm-header">
        <div className="apm-eyebrow">assignment desk</div>
        <h1 className="apm-title">Who's doing what, by when</h1>
      </div>

      <div className="apm-body">
        <InputPanel onExtracted={handleExtracted} triggerToast={triggerToast} />
        <TaskList
          tasks={tasks}
          allTasks={allTasks}
          filters={filters}
          onFilterChange={handleFilterChange}
          onTaskUpdated={handleTaskUpdated}
          onTaskDeleted={handleTaskDeleted}
          loading={loading}
          justAddedIds={justAddedIds}
          triggerToast={triggerToast}
        />
      </div>

      <div className={`apm-toast ${showToast ? 'show' : ''}`} id="apm-toast">
        {toastMsg}
      </div>
    </div>
  );
}
