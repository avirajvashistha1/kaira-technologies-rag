import { useEffect, useState } from 'react';
import type { DocumentSummary } from '../types';

const PAGE_SIZE = 10;

function DocumentsTab() {
  const [items, setItems] = useState<DocumentSummary[]>([]);
  const [total, setTotal] = useState(0);
  const [offset, setOffset] = useState(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadPage = async (newOffset: number) => {
    setLoading(true);
    setError(null);

    try {
      const response = await fetch(`/api/documents?limit=${PAGE_SIZE}&offset=${newOffset}`);
      if (!response.ok) {
        const errorBody = await response.json();
        throw new Error(errorBody.detail || 'Failed to load documents');
      }

      const data = await response.json();
      setItems(data.items);
      setTotal(data.total);
      setOffset(newOffset);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unexpected failure');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadPage(0);
  }, []);

  const hasPrev = offset > 0;
  const hasNext = offset + PAGE_SIZE < total;

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h2 className="text-lg font-semibold text-white">Postgres: source_documents</h2>
        <span className="text-sm text-neutral-400">{total} total rows</span>
      </div>

      {error && (
        <div className="rounded-3xl border border-neutral-800 bg-neutral-950/60 p-4 text-neutral-200">{error}</div>
      )}

      <div className="space-y-3">
        {items.map((doc) => (
          <div key={doc.id} className="rounded-3xl border border-neutral-800 bg-neutral-900 p-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <p className="text-sm font-semibold text-neutral-100">
                #{doc.id} — {doc.title}
              </p>
              <span className="text-xs uppercase tracking-wide text-neutral-500">
                {doc.source || 'unknown'}
              </span>
            </div>
            {doc.created_at && (
              <p className="mt-1 text-xs text-neutral-500">{new Date(doc.created_at).toLocaleString()}</p>
            )}
            <p className="mt-2 whitespace-pre-wrap text-sm text-neutral-400">{doc.content}</p>
          </div>
        ))}

        {!loading && items.length === 0 && !error && (
          <p className="text-sm text-neutral-400">No documents found.</p>
        )}
      </div>

      <div className="flex items-center justify-between">
        <button
          onClick={() => loadPage(Math.max(0, offset - PAGE_SIZE))}
          disabled={!hasPrev || loading}
          className="rounded-3xl border border-neutral-800 bg-neutral-900 px-4 py-2 text-sm text-neutral-200 transition hover:border-rose-500 disabled:cursor-not-allowed disabled:opacity-40"
        >
          Previous
        </button>
        <span className="text-sm text-neutral-400">
          {total === 0 ? '0 / 0' : `${offset + 1}-${Math.min(offset + PAGE_SIZE, total)} / ${total}`}
        </span>
        <button
          onClick={() => loadPage(offset + PAGE_SIZE)}
          disabled={!hasNext || loading}
          className="rounded-3xl border border-neutral-800 bg-neutral-900 px-4 py-2 text-sm text-neutral-200 transition hover:border-rose-500 disabled:cursor-not-allowed disabled:opacity-40"
        >
          Next
        </button>
      </div>
    </div>
  );
}

export default DocumentsTab;
