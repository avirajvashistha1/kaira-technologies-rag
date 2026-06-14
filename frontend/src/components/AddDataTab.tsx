import { useState } from 'react';
import type { DocumentSummary } from '../types';

type SourceMode = 'text' | 'url';

function AddDataTab() {
  const [mode, setMode] = useState<SourceMode>('text');
  const [title, setTitle] = useState('');
  const [source, setSource] = useState('');
  const [content, setContent] = useState('');
  const [url, setUrl] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<DocumentSummary | null>(null);

  const submit = async () => {
    setSubmitting(true);
    setError(null);
    setResult(null);

    try {
      const body: Record<string, string> = { title: title.trim() };
      if (source.trim()) body.source = source.trim();

      if (mode === 'url') {
        body.url = url.trim();
      } else {
        body.content = content.trim();
      }

      const response = await fetch('/api/documents', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body),
      });

      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || 'Failed to add document');
      }

      setResult(data);
      setTitle('');
      setSource('');
      setContent('');
      setUrl('');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unexpected failure');
    } finally {
      setSubmitting(false);
    }
  };

  const canSubmit = title.trim() && (mode === 'url' ? url.trim() : content.trim());

  return (
    <div className="space-y-4">
      <h2 className="text-lg font-semibold text-white">Add data to the knowledge base</h2>
      <p className="text-sm text-neutral-400">
        New entries are saved to Postgres and immediately embedded into ChromaDB so they can be used by the chat.
      </p>

      <div className="space-y-3 rounded-3xl border border-neutral-800 bg-neutral-900 p-4">
        <div>
          <label className="mb-1 block text-sm font-semibold text-neutral-300">Title</label>
          <input
            type="text"
            value={title}
            onChange={(event) => setTitle(event.target.value)}
            placeholder="Document title"
            className="w-full rounded-2xl border border-neutral-800 bg-neutral-950 p-3 text-neutral-100 outline-none transition focus:border-rose-500 focus:ring-2 focus:ring-rose-500/20"
          />
        </div>

        <div>
          <label className="mb-1 block text-sm font-semibold text-neutral-300">Source label (optional)</label>
          <input
            type="text"
            value={source}
            onChange={(event) => setSource(event.target.value)}
            placeholder="e.g. manual, internal-wiki, https://..."
            className="w-full rounded-2xl border border-neutral-800 bg-neutral-950 p-3 text-neutral-100 outline-none transition focus:border-rose-500 focus:ring-2 focus:ring-rose-500/20"
          />
        </div>

        <div className="flex gap-2">
          <button
            onClick={() => setMode('text')}
            className={`rounded-2xl px-4 py-2 text-sm font-semibold transition ${
              mode === 'text' ? 'bg-rose-600 text-white' : 'border border-neutral-800 text-neutral-300'
            }`}
          >
            Paste text
          </button>
          <button
            onClick={() => setMode('url')}
            className={`rounded-2xl px-4 py-2 text-sm font-semibold transition ${
              mode === 'url' ? 'bg-rose-600 text-white' : 'border border-neutral-800 text-neutral-300'
            }`}
          >
            Fetch from URL
          </button>
        </div>

        {mode === 'text' ? (
          <div>
            <label className="mb-1 block text-sm font-semibold text-neutral-300">Content</label>
            <textarea
              rows={6}
              value={content}
              onChange={(event) => setContent(event.target.value)}
              placeholder="Paste the text content to embed..."
              className="w-full rounded-2xl border border-neutral-800 bg-neutral-950 p-3 text-neutral-100 outline-none transition focus:border-rose-500 focus:ring-2 focus:ring-rose-500/20"
            />
          </div>
        ) : (
          <div>
            <label className="mb-1 block text-sm font-semibold text-neutral-300">URL</label>
            <input
              type="text"
              value={url}
              onChange={(event) => setUrl(event.target.value)}
              placeholder="https://example.com/article"
              className="w-full rounded-2xl border border-neutral-800 bg-neutral-950 p-3 text-neutral-100 outline-none transition focus:border-rose-500 focus:ring-2 focus:ring-rose-500/20"
            />
            <p className="mt-1 text-xs text-neutral-500">
              The page will be fetched on the server and its text content extracted.
            </p>
          </div>
        )}

        <button
          onClick={submit}
          disabled={!canSubmit || submitting}
          className="inline-flex items-center justify-center rounded-2xl bg-rose-500 px-6 py-3 text-sm font-semibold text-neutral-950 transition hover:bg-rose-500 disabled:cursor-not-allowed disabled:bg-neutral-700"
        >
          {submitting ? 'Adding…' : 'Add to knowledge base'}
        </button>
      </div>

      {error && (
        <div className="rounded-3xl border border-neutral-800 bg-neutral-950/60 p-4 text-neutral-200">{error}</div>
      )}

      {result && (
        <div className="rounded-3xl border border-emerald-800 bg-emerald-950/40 p-4 text-emerald-200">
          Added document #{result.id} — {result.title} ({result.source})
        </div>
      )}
    </div>
  );
}

export default AddDataTab;
