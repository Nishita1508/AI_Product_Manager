import { useState, useRef, useEffect, useCallback } from 'react';
import { SAMPLE_NOTE, extractTasks } from '../api';

export default function InputPanel({ onExtracted, triggerToast }) {
  const [notes, setNotes] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleExtract = async () => {
    const trimmed = notes.trim();
    setError('');
    if (!trimmed) {
      setError('Paste some meeting notes first.');
      return;
    }

    setLoading(true);
    try {
      const created = await extractTasks(trimmed);
      if (!created || created.length === 0) {
        setError('No clear tasks were found in that text.');
      } else {
        onExtracted(created);
      }
    } catch (err) {
      setError('Extraction failed: ' + (err.message || err));
    } finally {
      setLoading(false);
    }
  };

  const handleSample = () => {
    setNotes(SAMPLE_NOTE);
    setError('');
  };

  return (
    <div className="apm-draft">
      <div className="apm-eyebrow-sm">current draft</div>
      <div className="apm-paper">
        <textarea
          className="apm-notes"
          id="apm-notes"
          value={notes}
          onChange={(e) => {
            setNotes(e.target.value);
            if (error) setError('');
          }}
          placeholder="Paste meeting notes here — e.g. Sarah will finish the onboarding mockups by Friday. Jon needs to follow up with legal next week, high priority..."
        />
      </div>
      
      {error && (
        <div className="apm-error" id="apm-error-slot">
          {error}
        </div>
      )}
      
      <div className="apm-btn-row">
        <button
          className="apm-btn apm-btn-primary"
          id="apm-parse"
          onClick={handleExtract}
          disabled={loading}
        >
          {loading ? 'Assigning…' : 'Assign tasks'}
        </button>
        <button
          className="apm-btn apm-btn-ghost"
          id="apm-sample"
          onClick={handleSample}
          disabled={loading}
        >
          Use a sample note
        </button>
      </div>
    </div>
  );
}

function useDebouncedCallback(callback, delay) {
  const timer = useRef(null);
  const callbackRef = useRef(callback);
  callbackRef.current = callback;

  useEffect(() => () => clearTimeout(timer.current), []);

  return useCallback(
    (...args) => {
      clearTimeout(timer.current);
      timer.current = setTimeout(() => callbackRef.current(...args), delay);
    },
    [delay]
  );
}

export { useDebouncedCallback };
