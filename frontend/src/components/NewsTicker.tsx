import { useEffect, useState } from 'react';
import type { NewsItem } from '../types';

const REFRESH_INTERVAL_MS = 5 * 60 * 1000;

function NewsTicker() {
  const [items, setItems] = useState<NewsItem[]>([]);

  useEffect(() => {
    const loadNews = async () => {
      try {
        const response = await fetch('/api/news');
        if (!response.ok) return;
        const data = await response.json();
        setItems(data.items ?? []);
      } catch {
        // ignore network errors; keep showing the previous headlines
      }
    };

    loadNews();
    const interval = setInterval(loadNews, REFRESH_INTERVAL_MS);
    return () => clearInterval(interval);
  }, []);

  if (items.length === 0) return null;

  const headline = items.map((item) => item.title).join('     •     ');

  return (
    <div className="fixed inset-x-0 bottom-0 z-50 overflow-hidden border-t border-neutral-800 bg-neutral-950/95 py-2 backdrop-blur">
      <div className="flex whitespace-nowrap">
        <div className="ticker-track flex shrink-0 items-center gap-3 pr-8 text-sm text-neutral-300">
          <span className="shrink-0 rounded-full bg-rose-600 px-3 py-1 text-xs font-bold uppercase tracking-wide text-white">
            BBC News
          </span>
          <span>{headline}</span>
        </div>
        <div className="ticker-track flex shrink-0 items-center gap-3 pr-8 text-sm text-neutral-300" aria-hidden="true">
          <span className="shrink-0 rounded-full bg-rose-600 px-3 py-1 text-xs font-bold uppercase tracking-wide text-white">
            BBC News
          </span>
          <span>{headline}</span>
        </div>
      </div>
    </div>
  );
}

export default NewsTicker;
